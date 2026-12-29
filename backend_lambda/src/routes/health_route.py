from fastapi import APIRouter, Depends, HTTPException
from botocore.exceptions import BotoCoreError, ClientError

from src.core.database import get_backend_state_table
from src.core.config import Settings, get_settings

from src.repository.health_repository import (
    HealthRepository,
)

from src.services.health_service import (
    HealthService,
)

from src.schemas.health import HealthResponse


router = APIRouter(
    prefix="/api",
    tags=["Platform"],
)


def get_health_service(
    settings: Settings = Depends(get_settings),
) -> HealthService:

    return HealthService(
        settings=settings,
        repository=HealthRepository(),
    )


@router.get(
    "/health",
    response_model=HealthResponse,
)
def health(
    deep: bool = False,
    service: HealthService = Depends(
        get_health_service
    ),
) -> HealthResponse:

    if deep and service.settings.environment != "local":
        raise HTTPException(
            status_code=403,
            detail="Deep health is not enabled in this environment.",
        )

    return service.get_health(deep=deep)



@router.get("/health/database")
def database_health():

    try:
        table = get_backend_state_table()

        table.load()

        return {
            "status": "connected",
            "table_name": table.name,
            "table_status": table.table_status,
        }

    except (BotoCoreError, ClientError) as exc:

        raise HTTPException(
            status_code=503,
            detail="DynamoDB connection failed",
        ) from exc