"""External Converter readiness diagnostics using the existing Adapter protocol."""
from .model import Diagnostic, Model, ModelError


class UnavailableConverterAdapter:
    def __init__(self, provider: str, reason: str):
        if not provider.strip() or not reason.strip():
            raise ValueError("Converter provider and blocking reason must be supplied.")
        self.provider, self.reason = provider, reason

    def adapt(self, source: object) -> Model:
        raise ModelError(Diagnostic.at(
            "external-converter-blocked", (), f"{self.provider}: {self.reason}",
            source_text=source if isinstance(source, str) else None,
        ))
