"""What every page shares: the app's settings, a database connection per request, who is using it, and
the templates."""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from .. import generator  # noqa: F401  (puts the modules of the generator on the path)
import store
from fastapi import Request
from fastapi.templating import Jinja2Templates

HERE = Path(__file__).parent
MASTERS = ("workbooks", "database")
templates = Jinja2Templates(directory=HERE / "templates")


def quote_path(value):
    """A catalog number as the tail of a URL: `/` stays, everything else that is not plain is escaped."""
    return quote(str(value), safe="/")


templates.env.filters["urlpath"] = quote_path


@dataclass
class Config:
    url: str                 # the database
    master: str              # workbooks: Excel holds the library and the pages only read it; database: parts are edited here
    footprints: Path         # where the footprint drawings are

    @property
    def editable(self):
        return self.master == "database"


def current_user(request):
    """Who the proxy in front of the app says is using it (Cloudflare Access); "dev" when there is none."""
    return request.headers.get("Cf-Access-Authenticated-User-Email") or "dev"


def get_db(request: Request):
    """One short-lived connection for the request: committed when the route returns, rolled back when it fails."""
    with store.connect(request.app.state.config.url) as db:
        yield db


def render(request, name, status=200, **context):
    context.update(user=current_user(request), config=request.app.state.config)
    return templates.TemplateResponse(request, name, context, status_code=status)
