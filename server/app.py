"""The web app: `uvicorn server.app:app`. create_app() takes its settings as arguments, falling back to the
environment, so more than one app can run in a process (the tests make a workbooks-master one and a
database-master one).

    TAS_DATABASE_URL     the database (required)
    TAS_LIBRARY_MASTER   workbooks (default): Parts.xlsx is the master copy and the pages only read the library;
                         database: parts are edited in the pages
"""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import generator  # noqa: F401  (puts the modules of the generator on the path)
from .web import admin, parts
from .web.common import HERE, MASTERS, Config
import settings
import store


def create_app(database_url=None, master=None, footprints=None):
    url = database_url or settings.DATABASE
    master = master or os.environ.get("TAS_LIBRARY_MASTER") or "workbooks"
    if not url:
        raise RuntimeError("TAS_DATABASE_URL is not set")
    if master not in MASTERS:
        raise RuntimeError(f"TAS_LIBRARY_MASTER is '{master}'; it is one of {', '.join(MASTERS)}")

    @asynccontextmanager
    async def lifespan(app):
        with store.connect(url) as db:
            store.create(db)
        yield

    app = FastAPI(title="TAS Panels", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.config = Config(url, master, Path(footprints or settings.FOOTPRINTS))

    @app.middleware("http")
    async def same_site_only(request, call_next):
        """A form on another site cannot change anything here: a browser says where a request comes from
        (Sec-Fetch-Site), and one that changes data must come from these pages or from no page at all."""
        if request.method not in ("GET", "HEAD", "OPTIONS") and                 request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
            return JSONResponse({"detail": "This request came from another site."}, status_code=403)
        return await call_next(request)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    app.include_router(parts.router)
    app.include_router(admin.router)

    @app.get("/health")
    def health():
        try:
            with store.connect(url) as db:
                return {"ok": True, "parts": db.execute("select count(*) from parts").fetchone()[0]}
        except Exception as e:
            return JSONResponse({"ok": False, "error": str(e)}, status_code=503)

    @app.get("/", include_in_schema=False)
    def home():
        return RedirectResponse("/parts")

    return app


def __getattr__(name):
    """`server.app:app` is made when uvicorn asks for it, so importing this module needs no settings."""
    if name == "app":
        globals()["app"] = create_app()
        return globals()["app"]
    raise AttributeError(name)
