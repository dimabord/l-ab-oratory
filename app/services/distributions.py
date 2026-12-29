"""List the engine's distributions and draw them for the web page."""
import math
from typing import Any

from app.domain.distributions.distributions import Distribution

# draw_distribution() needs a sample size; the page does not ask for one.
SAMPLE_SIZE = 10_000


class UnknownDistribution(LookupError):
    pass


class InvalidParameters(ValueError):
    pass


class EngineError(RuntimeError):
    pass


def _registry() -> dict[str, type[Distribution]]:
    """Every concrete Distribution subclass, so new ones appear on the page by themselves."""
    found: dict[str, type[Distribution]] = {}
    pending = list(Distribution.__subclasses__())
    while pending:
        cls = pending.pop(0)
        pending.extend(cls.__subclasses__())
        if not cls.__abstractmethods__:
            found[cls.__name__] = cls
    return found


def list_distributions() -> list[dict[str, Any]]:
    result = []
    for name, cls in _registry().items():
        distribution = cls()
        parameters = distribution.get_distribution_parameters()
        result.append({
            "name": name,
            "description": distribution.get_distribution_description(),
            "parameters": [{"name": k, "description": v} for k, v in parameters.items()],
        })
    return result


def draw(name: str, parameters: dict[str, float]) -> dict[str, list[float]]:
    cls = _registry().get(name)
    if cls is None:
        raise UnknownDistribution(f"Unknown distribution: {name}")
    distribution = cls()
    expected = set(distribution.get_distribution_parameters())
    if set(parameters) != expected:
        raise InvalidParameters(f"Expected parameters: {', '.join(sorted(expected))}")

    try:
        x, y = distribution.draw_distribution(**parameters, n=SAMPLE_SIZE)
        xs, ys = [float(v) for v in x], [float(v) for v in y]
    except ValueError as error:
        raise InvalidParameters(str(error)) from error
    except Exception as error:
        raise EngineError(f"{type(error).__name__}: {error}") from error

    if len(xs) != len(ys):
        raise EngineError(f"draw_distribution returned {len(xs)} x values and {len(ys)} y values")
    if not all(map(math.isfinite, xs + ys)):
        raise EngineError("draw_distribution returned values that are not finite numbers")
    return {"x": xs, "y": ys}
