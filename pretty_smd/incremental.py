"""Update an SMD model through the existing atomic editor and local router."""

from dataclasses import asdict
from time import perf_counter

from src.layout.editor import validate_locks, validate_scene
from src.layout.engine import LayoutError, LayoutOptions
from .pipeline import InputError, generate, prepare_model
from .transactions import transaction


def update_model(previous_model, previous_layout, model, *, locked=None, options=None,
                 timeout=8, allow_fallback=True):
    """Preserve saved geometry for a model revision, with an explicit full-layout fallback."""
    started = perf_counter()
    previous_model, _ = prepare_model(previous_model, input_format="smd")
    model, _ = prepare_model(model, input_format="smd")
    options = options or LayoutOptions()
    locked = {} if locked is None else locked
    validate_scene(previous_model, previous_layout, timeout=timeout)
    validate_locks(previous_layout, locked)
    try:
        result = transaction(previous_model, previous_layout, [
            {"type": "replaceModel", "model": model},
        ], options=options, locked=locked, timeout=timeout)
        result["edit"]["fallback"] = False
    except (InputError, LayoutError) as error:
        if locked or not allow_fallback:
            raise
        generated = generate(model, options=options, timeout=timeout)
        result = {"model": generated.model, "layout": generated.layout, "svg": generated.svg,
                  "quality": generated.quality, "diagnostics": [asdict(item) for item in generated.warnings],
                  "edit": {"fallback": True, "fullLayout": True, "reason": str(error)}}
    before, after = previous_layout["nodes"], result["layout"]["nodes"]
    common = set(before) & set(after)
    displacement = sum(
        ((after[key]["bounds"]["x"]-before[key]["bounds"]["x"])**2+
         (after[key]["bounds"]["y"]-before[key]["bounds"]["y"])**2)**.5 for key in common
    )
    result["edit"].update(total_ms=round((perf_counter()-started)*1000, 3),
                          node_displacement=round(displacement, 3))
    return result
