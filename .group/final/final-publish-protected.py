"""Run groupctl's interactive FINAL checks and publish evidence on the personal branch."""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from groupctl import finalization
from groupctl.core import GroupError, Repository

MAIN = "7f0b3cae9774cb4ff94d58eaca096a8959042279"
CANDIDATE = "E-20261204T154510Z-yyyunx-e6f1e1c970"
BRANCH = "people/yyyunx/base-final-7f0b3cae9774"
REPORT = ".group/final/candidate.md"


class ReadyForHuman(Exception):
    pass


def run(repo_path, check_only):
    original_repo = finalization.repo
    original_confirm = finalization.confirm_candidate
    repo = Repository(repo_path)
    repo.clean()
    repo.fetch()
    if repo.branch != "main" or repo.head != MAIN or repo.output("rev-parse", repo.canonical) != MAIN:
        raise GroupError("Start on clean main at the frozen canonical commit.")
    if repo.identity() != "yyyunx":
        raise GroupError("The repository identity must match the candidate owner.")
    ref = f"refs/remotes/{repo.remote}/{BRANCH}"
    branch_head = repo.output("rev-parse", ref)
    if not repo.ancestor(MAIN, branch_head):
        raise GroupError("Candidate branch does not descend from frozen main.")
    paths = repo.output("diff", "--name-only", MAIN, branch_head).splitlines()
    if any(not path.startswith((".group/events/", ".group/final/")) for path in paths):
        raise GroupError("Candidate branch contains non-evidence changes.")

    with TemporaryDirectory() as temp:
        final_dir = Path(temp) / "final"
        final_dir.mkdir()
        (final_dir / "candidate.md").write_bytes(repo.git("show", f"{ref}:{REPORT}", binary=True).stdout)

        class EvidencePaths:
            def __truediv__(self, path):
                if path.startswith("final/"):
                    return Path(temp) / path
                return repo.root / ".group" / path

        class CanonicalValidation(Repository):
            def publish(self, event, extra=(), *, expected_public_ids=None, expected_canonical=None):
                finalization.canonical_ready(self)
                if self.head != MAIN or expected_canonical != MAIN:
                    raise GroupError("Main moved during confirmation.")
                if self.output("rev-parse", ref) != branch_head:
                    raise GroupError("Candidate branch moved during confirmation.")
                publication_branch = f"people/yyyunx/final-evidence-{event['event_id']}"
                self.git("switch", "-c", publication_branch, branch_head)
                for path in extra:
                    shutil.copyfile(final_dir / Path(path).name, self.root / path)

                publisher = Repository(self.root)
                if publisher.output("rev-parse", publisher.canonical) != MAIN:
                    raise GroupError("Main moved before publication.")
                return publisher.publish(event, extra, expected_public_ids=expected_public_ids)

        validator = CanonicalValidation(repo.root)
        validator.meta = EvidencePaths()
        try:
            finalization.repo = lambda _: validator
            if check_only:
                def stop_at_confirmation(*_):
                    raise ReadyForHuman
                finalization.confirm_candidate = stop_at_confirmation
            result = finalization.final_publish(SimpleNamespace(
                repo=repo_path, candidate=CANDIDATE, confirm=True, confirmation_file=None))
            print(result["event"]["event_id"])
        except ReadyForHuman:
            print(f"Ready for human confirmation: {CANDIDATE} at {MAIN}")
        finally:
            finalization.repo = original_repo
            finalization.confirm_candidate = original_confirm


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    run(args.repo.resolve(), args.check_only)
