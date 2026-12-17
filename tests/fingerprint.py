"""What a package draws, reduced to something two builds can be compared by.

A page's fingerprint is a hash of its words (text and place), its line work and its images, with
coordinates rounded to 0.05 pt, so the same drawing made on Windows and on Linux, or saved twice,
compares equal while any moved line or changed word does not. The file's bytes are not compared:
a PDF carries dates and identifiers that change on every save.
"""
import hashlib
import json

import fitz

ROUND = 0.05


def _r(v):
    return round(round(float(v) / ROUND) * ROUND, 2)


def _item(it):
    out = [it[0]]
    for a in it[1:]:
        if isinstance(a, (int, float)):
            out.append(_r(a))
        elif hasattr(a, "__iter__"):          # Point, Rect, Quad
            out.append([_r(v) if isinstance(v, (int, float)) else [_r(w) for w in v] for v in a])
        else:
            out.append(str(a))
    return out


def page_content(page):
    """(words, line work, images) of a page, normalised and sorted."""
    words = sorted((w[4], _r(w[0]), _r(w[1]), _r(w[2]), _r(w[3])) for w in page.get_text("words"))
    lines = []
    for d in page.get_drawings():
        lines.append(json.dumps([
            [_item(it) for it in d["items"]], d.get("type"), _r(d.get("width") or 0), d.get("dashes"),
            [_r(c) for c in (d.get("color") or ())], [_r(c) for c in (d.get("fill") or ())]], sort_keys=True))
    lines.sort()
    images = sorted((_r(i["bbox"][0]), _r(i["bbox"][1]), _r(i["bbox"][2]), _r(i["bbox"][3]), i["width"], i["height"])
                    for i in page.get_image_info())
    return words, lines, images


def page_hash(page):
    return hashlib.sha256(json.dumps(page_content(page), sort_keys=True).encode()).hexdigest()[:16]


def fingerprint(pdf):
    """{"pages": [hash per page], "embedded": {name: hash}} of a package."""
    doc = fitz.open(pdf)
    try:
        embedded = {}
        for name in sorted(doc.embfile_names()):
            data = doc.embfile_get(name)
            try:                                # the generator's maps are JSON: compare their content, not their bytes
                data = json.dumps(json.loads(data), sort_keys=True).encode()
            except ValueError:
                pass
            embedded[name] = hashlib.sha256(data).hexdigest()[:16]
        return {"pages": [page_hash(p) for p in doc], "embedded": embedded}
    finally:
        doc.close()


def differences(got, want):
    """Readable differences between two fingerprints: [] when they match."""
    out = []
    if len(got["pages"]) != len(want["pages"]):
        out.append(f"{len(got['pages'])} pages, expected {len(want['pages'])}")
    out += [f"page {n + 1} differs" for n, (a, b) in enumerate(zip(got["pages"], want["pages"])) if a != b]
    for name in sorted(set(got["embedded"]) | set(want["embedded"])):
        if got["embedded"].get(name) != want["embedded"].get(name):
            out.append(f"embedded {name} differs")
    return out
