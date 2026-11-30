from fastapi import FastAPI

from ..configuration import settings
from ..configuration.container import Application
from .routes import create_router
from .tickets_routes import create_tickets_router


def create_web_app(application: Application) -> FastAPI:
    app = FastAPI(title="SLV AI API")
    app.include_router(create_router(
        application.chat_controller,
        application.transcription_controller,
        settings.TRANSCRIBE_MAX_BYTES,
    ))
    app.include_router(create_tickets_router(
        application.ingest_tickets_use_case,
        application.delete_tickets_use_case,
        application.search_tickets_use_case,
    ))
    return app
