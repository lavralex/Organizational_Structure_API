from fastapi import FastAPI

from app.api import departments_router


def create_app() -> FastAPI:
    app = FastAPI(title="Org Structure API", version="0.1.0")
    app.include_router(departments_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
