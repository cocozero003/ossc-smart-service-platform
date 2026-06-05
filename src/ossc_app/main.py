from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from ossc_app.core.config import BASE_DIR, settings
from ossc_app.db.database import init_db
from ossc_app.features.auth.routes import router as auth_router
from ossc_app.features.booking.routes import router as booking_router
from ossc_app.features.dashboard.routes import router as dashboard_router


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    app.include_router(dashboard_router)
    app.include_router(auth_router)
    app.include_router(booking_router)

    @app.on_event("startup")
    async def startup_event():
        init_db()

    @app.get("/health")
    async def health_check():
        return {"status": "ok", "service": settings.app_name}

    return app


app = create_app()
