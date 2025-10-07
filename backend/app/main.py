from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import auth, events, bookings
from .middleware import booking_logging_middleware


def create_app() -> FastAPI:
    app = FastAPI(title="EventEase API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.middleware("http")(booking_logging_middleware)

    app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
    app.include_router(events.router, prefix="/api/events", tags=["events"])
    app.include_router(bookings.router, prefix="/api/bookings", tags=["bookings"])

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()


