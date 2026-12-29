import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, FiniteFloat

from app.services import distributions

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


class DrawRequest(BaseModel):
    parameters: dict[str, FiniteFloat]


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/distributions")
def list_distributions() -> list[dict]:
    return distributions.list_distributions()


@router.post("/distributions/{name}/draw")
def draw_distribution(name: str, request: DrawRequest) -> dict[str, list[float]]:
    try:
        return distributions.draw(name, request.parameters)
    except distributions.UnknownDistribution as error:
        raise HTTPException(404, str(error)) from error
    except distributions.InvalidParameters as error:
        raise HTTPException(422, str(error)) from error
    except distributions.EngineError as error:
        logger.exception("Engine failed to draw %s", name)
        raise HTTPException(500, f"The engine failed. {error}") from error
