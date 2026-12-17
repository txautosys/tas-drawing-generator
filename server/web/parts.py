"""The parts pages: the table with its filters, one part with its drawing, where it is used and what it
costs, and the form that edits it when the database is the master copy of the library.

Rows are read from the database on every request (store.read or SQL), never through library.py, which
keeps the library it first read for the life of the process.
"""
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse, Response

from . import partform
from .common import get_db, quote_path, render
import footprints
import store
from project import text

router = APIRouter()

ATTENTION = {
    "footprint": ("No footprint", lambda r: not text(r["Footprint"])),
    "size": ("No size", lambda r: not text(r["Width (in)"]) or not text(r["Height (in)"])),
    "placement": ("No placement", lambda r: not text(r["Placement"])),
}
PRICE_FIELDS = ("vendor", "price", "currency", "quoted_on", "source", "note")
LONG = ("Notes", "Description")


async def posted(request: Request):
    return dict(await request.form())


def size(row):
    w, h = text(row["Width (in)"]), text(row["Height (in)"])
    return f"{w or '?'} x {h or '?'}" if w or h else ""


def listing(row):
    return {"catalog": text(row["Catalog"]), "mfg": text(row["Mfg"]), "kind": text(row["Kind"]),
            "description": text(row["Description"]), "mounting": text(row["Mounting"]),
            "placement": text(row["Placement"]), "size": size(row), "footprint": bool(text(row["Footprint"])),
            "last_used": text(row["Last used"])}


@router.get("/parts")
def parts_page(request: Request, q: str = "", kind: str = "", attention: str = "", db=Depends(get_db)):
    if attention and attention not in ATTENTION:
        raise HTTPException(400, f"attention is one of {', '.join(ATTENTION)}")
    rows = store.read(db, "Parts")
    needle = q.strip().lower()
    shown = [r for r in rows
             if (not needle or needle in " ".join(text(r[h]) for h in ("Catalog", "Mfg", "Description")).lower())
             and (not kind or text(r["Kind"]) == kind)
             and (not attention or ATTENTION[attention][1](r))]

    def link(key):
        query = {"q": q, "kind": kind, "attention": "" if key == attention else key}
        return "/parts?" + urlencode({k: v for k, v in query.items() if v})

    filters = [{"label": label, "count": sum(1 for r in rows if test(r)), "active": key == attention, "url": link(key)}
               for key, (label, test) in ATTENTION.items()]
    kinds = sorted({text(r["Kind"]) for r in rows} - {""})
    return render(request, "parts.html", parts=[listing(r) for r in shown], total=len(rows), q=q, kind=kind,
                  attention=attention, kinds=kinds, filters=filters, active="parts")


# ---- one part -----------------------------------------------------------------------------------------
def part_row(db, catalog):
    """(the part's data as stored, the Parts columns in order), or 404."""
    found = db.execute("select data from parts where catalog = %s", (catalog,)).fetchone()
    if not found:
        raise HTTPException(404, f"No part '{catalog}' in the library")
    return found[0], store.columns(db, "Parts")


def resolve(db, entries):
    """What each entry of a Requires cell is: a Picks Need, a catalog in the library, or neither
    (library.requires' rule: a Need wins, the first pick for it)."""
    picks = {text(r["Need"]).lower(): text(r["Catalog"]) for r in reversed(store.read(db, "Picks"))}
    have = {r[0] for r in db.execute("select catalog from parts")}
    out = []
    for entry in (e.strip() for e in entries.split(",")):
        if not entry:
            continue
        if entry.lower() in picks:
            out.append({"entry": entry, "what": "Picks need", "catalog": picks[entry.lower()]})
        elif entry in have:
            out.append({"entry": entry, "what": "Catalog", "catalog": entry})
        else:
            out.append({"entry": entry, "what": "Unresolved", "catalog": ""})
    return out


def drawing(config, value):
    """The footprint file a Parts row's Footprint names, or None when there is none or it is not in the folder."""
    root = Path(config.footprints).resolve()
    try:
        path = (root / value).resolve()
    except (OSError, ValueError):
        return None
    return path if value and root in path.parents and path.is_file() else None


def part_page(request, db, catalog, status=200, typed=None, errors=None, price=None, price_error=""):
    data, names = part_row(db, catalog)
    config = request.app.state.config
    fields = [{"name": h, "value": typed[h] if typed and h in typed else text(data.get(h)),
               "editable": config.editable and h not in partform.READ_ONLY,
               "long": h in LONG, "error": (errors or {}).get(h, "")} for h in names]
    prices = db.execute("select id, vendor, price, currency, quoted_on, source, note from prices where catalog = %s "
                        "order by quoted_on desc nulls last, created_at desc, id desc", (catalog,)).fetchall()
    footprint = text(data.get("Footprint"))
    return render(request, "part.html", status=status, catalog=catalog, fields=fields, active="parts",
                  used=[u for u in text(data.get("Used in")).split("; ") if u],
                  picks=[r for r in store.read(db, "Picks") if text(r["Catalog"]) == catalog],
                  requires=resolve(db, text(data.get("Requires"))), prices=prices, errors=errors or {},
                  footprint=footprint, drawing=drawing(config, footprint) is not None,
                  price=price or {"currency": "USD"}, price_error=price_error)


@router.get("/parts/{catalog:path}/footprint.svg")
def footprint_svg(request: Request, catalog: str, db=Depends(get_db)):
    data, _ = part_row(db, catalog)
    path = drawing(request.app.state.config, text(data.get("Footprint")))
    if not path:
        raise HTTPException(404, f"'{catalog}' has no footprint drawing")
    fp = footprints.load(str(path))
    margin = max(fp.x1 - fp.x0, fp.y1 - fp.y0) * 0.04
    box = f"{fp.x0 - margin:.4f} {-fp.y1 - margin:.4f} {fp.x1 - fp.x0 + 2 * margin:.4f} {fp.y1 - fp.y0 + 2 * margin:.4f}"
    paths = "".join('<path d="M' + " L".join(f"{x:.4f},{-y:.4f}" for x, y in line) + '" fill="none" stroke="#1f2933" '
                    'stroke-width="1" vector-effect="non-scaling-stroke"/>' for line in fp.lines)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{paths}</svg>'
    return Response(svg, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=300"})


# ---- prices -------------------------------------------------------------------------------------------
def parse_price(form):
    """(the price as it is stored, what is wrong with it)."""
    vendor, source, note = (str(form.get(k, "")).strip() for k in ("vendor", "source", "note"))
    currency = str(form.get("currency", "")).strip().upper() or "USD"
    if not vendor:
        return None, "The vendor is needed."
    try:
        amount = Decimal(str(form.get("price", "")).strip())
        if not 0 < amount < 10 ** 10:
            raise InvalidOperation
    except InvalidOperation:
        return None, "The price must be a number above zero."
    quoted = str(form.get("quoted_on", "")).strip()
    try:
        quoted_on = date.fromisoformat(quoted) if quoted else None
    except ValueError:
        return None, "The quote date must be a date, YYYY-MM-DD, or blank."
    return (vendor, amount, currency, quoted_on, source or None, note or None), ""


@router.post("/parts/{catalog:path}/prices/{price_id:int}/delete")
def delete_price(catalog: str, price_id: int, db=Depends(get_db)):
    if not db.execute("delete from prices where id = %s and catalog = %s", (price_id, catalog)).rowcount:
        raise HTTPException(404, "No such price")
    return RedirectResponse(f"/parts/{quote_path(catalog)}#prices", status_code=303)


@router.post("/parts/{catalog:path}/prices")
def add_price(request: Request, catalog: str, form=Depends(posted), db=Depends(get_db)):
    part_row(db, catalog)
    found, error = parse_price(form)
    if error:
        return part_page(request, db, catalog, status=422, price={k: form.get(k, "") for k in PRICE_FIELDS},
                         price_error=error)
    db.execute("insert into prices (catalog, vendor, price, currency, quoted_on, source, note) "
               "values (%s, %s, %s, %s, %s, %s, %s)", (catalog, *found))
    return RedirectResponse(f"/parts/{quote_path(catalog)}#prices", status_code=303)


# ---- editing ------------------------------------------------------------------------------------------
@router.get("/parts/{catalog:path}")
def part(request: Request, catalog: str, db=Depends(get_db)):
    return part_page(request, db, catalog)


@router.post("/parts/{catalog:path}")
def update_part(request: Request, catalog: str, form=Depends(posted), db=Depends(get_db)):
    if not request.app.state.config.editable:
        raise HTTPException(403, "Parts are edited in Parts.xlsx and reloaded from it")
    stored, names = part_row(db, catalog)
    data, errors, typed = partform.parse(form, names, stored)
    if errors:
        return part_page(request, db, catalog, status=422, typed=typed, errors=errors)
    db.execute("update parts set data = %s, updated_at = now() where catalog = %s", (json.dumps(data), catalog))
    return RedirectResponse(f"/parts/{quote_path(catalog)}", status_code=303)
