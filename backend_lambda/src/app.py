from fastapi import FastAPI

from src.core.config import get_settings
from src.routes.health_route import router as health_router

from src.core.logger import (
    configure_logging,
    get_logger,
)

from src.core.middleware import (
    RequestContextMiddleware,
)

from src.core.exception_handlers import (
    register_exception_handlers,
)

from src.routes.health_route import (
    router as health_router,
)


logger = get_logger(__name__)


def create_app() -> FastAPI:

    settings = get_settings()

    configure_logging(
        level=settings.log_level,
    )

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Backend API for the PSD workflow application"
        ),
        debug=False,
    )

    # Register middleware
    app.add_middleware(
        RequestContextMiddleware
    )

    # Register exception handlers
    register_exception_handlers(app)

    # Register platform APIs

    app.include_router(health_router)

    logger.info(
        "FastAPI application initialized"
    )

    return app


app = create_app()