"""The panel record, and the knowledge page: what the database holds, reload it from the workbooks, take the
knowledge file out and put one in."""
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response

from .common import get_db, render
from .. import knowledge
import settings
import store
from project import text

router = APIRouter()


@router.get("/panels")
def panels_page(request: Request, db=Depends(get_db)):
    names = store.columns(db, "Panels")
    rows = [[text(r[h]) for h in names] for r in reversed(store.read(db, "Panels"))]
    return render(request, "panels.html", names=names, rows=rows, active="panels")


def admin_page(request, db, status=200, done="", failed=""):
    counts = {name: db.execute(f"select count(*) from {store.TABLES[name]}").fetchone()[0] for name in knowledge.TABS}
    counts["Prices"] = db.execute("select count(*) from prices").fetchone()[0]
    return render(request, "admin.html", status=status, counts=counts, done=done, failed=failed, active="admin")


@router.get("/admin")
def admin(request: Request, db=Depends(get_db)):
    return admin_page(request, db)


def tabs_line(counts):
    return ", ".join(f"{name} {n}" for name, n in counts.items())


@router.post("/admin/reload")
def reload(request: Request, db=Depends(get_db)):
    if request.app.state.config.editable:
        raise HTTPException(403, "The database is the master copy of the library: it is not reloaded from the workbooks")
    if not (Path(settings.LIBRARY) / "Parts.xlsx").exists():
        return admin_page(request, db, 422, failed=f"No Parts.xlsx in {settings.LIBRARY}.")
    try:
        counts = knowledge.load(db)
    except (ValueError, KeyError, OSError) as e:
        db.rollback()
        return admin_page(request, db, 422, failed=f"Not reloaded: {e}")
    return admin_page(request, db, done=f"Reloaded from the workbooks: {tabs_line(counts)}.")


@router.get("/admin/knowledge.zip")
def download(request: Request, db=Depends(get_db)):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "knowledge.zip"
        knowledge.export(db, path, request.app.state.config.footprints)
        body = path.read_bytes()
    name = f"tas-knowledge-{date.today().isoformat()}.zip"
    return Response(body, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="{name}"'})


@router.post("/admin/import")
async def load_file(request: Request, db=Depends(get_db)):
    form = await request.form()
    upload = form.get("file")
    if not form.get("confirm"):
        return admin_page(request, db, 422, failed="Tick the box to confirm: loading a file replaces the library.")
    if not hasattr(upload, "read") or not upload.filename:
        return admin_page(request, db, 422, failed="Choose a knowledge file to load.")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "knowledge.zip"
        path.write_bytes(await upload.read())
        try:
            counts, drawings = knowledge.import_(db, path, request.app.state.config.footprints)
        except (zipfile.BadZipFile, KeyError, ValueError, OSError) as e:
            db.rollback()
            return admin_page(request, db, 422, failed=f"Not loaded: {e}")
    return admin_page(request, db, done=f"Loaded {upload.filename}: {tabs_line(counts)}, {drawings} drawings.")
