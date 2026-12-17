"""The enclosure layout sheet (ENC): top, front and right side views of the enclosure with the
parts on its door, inside its top and on top of it, from the panel's layout plan.

Views are the enclosure's library drawings: the Footprint column holds the front view
(<catalog>_FNT); the top and right side views sit beside it as <catalog>_TOP and _RTSD.
Parts are placed by position: CENTER, TOP, TOP LEFT, TOP RIGHT, or "x, y" inches from the
door's top-left corner, at the part's centre. Parts on top (TOP) go on the top view: LEFT,
RIGHT, CENTER or inches from the left end, centred front to back, drawn as their plan footprint
(the library drawing, or a box of the part's Width and Height).
"""
import re

from fitz import Point as P

import footprints as fp
import library
import panel_layouts as pl

LABEL = 7.77                       # view titles, as the samples
PLATE = 2.25                       # in, the square legend plate round a 30 mm door device (six packages: SPM PCC, PTS1, PTS2, stock 15 and 25 HP, Titan)


def _size(catalog):
    """Height, width, depth in inches from the catalog number: Hoffman CSD603612 and A606012LP,
    Saginaw SCE-60EL4812LPPL (60 x 48 x 12)."""
    m = re.search(r"(\d{2})[A-Z]*(\d{2})(\d{2})", catalog)
    return tuple(int(g) for g in m.groups()) if m else None


HANG = 0.75     # in, a part hung from the inside top: its top this far below the body top, clear of the door flange


def _inside(cat):
    """An inside part as seen with the door open, drawn as its TAS drawing has it: the enclosure light
    (7L_PANEL_LIGHT_FNT) with its brackets up against the inside top, as on TAS's HOFL MPP ENC sheet."""
    return pl._fp(cat)


def _position(text, W, H):
    t = text.strip().upper() or "CENTER"
    named = {"CENTER": (W / 2, H / 2), "TOP": (W / 2, 2.0), "TOP LEFT": (4.0, 2.0), "TOP RIGHT": (W - 4.0, 2.0)}
    if t in named:
        return named[t]
    x, y = (float(v) for v in t.split(","))
    return x, y


def _legend(label, width, size):
    """A legend's lines, two at most: broken at " / " where the plan says, else where the width ends."""
    if " / " in label:
        return [s.strip() for s in label.split(" / ")][:2]
    lines = [""]
    for word in label.split():
        if lines[-1] and (len(lines[-1]) + 1 + len(word)) * size * 0.62 > width and len(lines) < 2:
            lines.append(word)
        else:
            lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def draw(sh, plan, items):
    cat = plan.enclosure
    front_path = library.footprint(cat)
    H, W, D = _size(cat)
    if front_path:
        front = fp.load(front_path)
        top = fp.load(front_path.replace("_FNT", "_TOP"))
        side = fp.load(front_path.replace("_FNT", "_RTSD"))
    else:                                                # no maker drawing yet: the body as three plain boxes
        front, top, side = fp.box(W, H), fp.box(W, D), fp.box(D, H)

    # The enclosure drawings include lifting eyes, stands, feet and flanges, so the views are placed by
    # their outlines and the parts by the body (W x H x D) inside the front view. The three views of
    # one enclosure share the CAD drawing's origin: the top view its x, the side view its y.
    # Layout in inches, y up, the front view's origin at (0, 0).
    # A drawing whose long edges are broken a little short of the body (Hoffman A903620FS_FNT: 80.98 of 90 in)
    # is read again at 80%, so the door's parts are placed from the body's top and not the lifting eyes' (Ranchland
    # ASP layout review 2026-11-19: 3.26 in high).
    body = front.body(W, H) or front.body(W, H, share=0.8)
    bx, by = (body[0], body[3]) if body else (front.x0, front.y1)     # the body's top-left corner
    gap = 5.0                                            # in, between views
    tx = 0.0
    ty = front.y1 + gap - top.y0                         # top view's origin: its door side gap above the front view
    # A full inner door gives the enclosure two faces, and the sheet shows both (LAY-042): the front view with the
    # door closed, then the same view with the outer door open, the inner door and its devices on it.
    inner_w = inner_h = 0.0
    if plan.inner_panel:
        _row = library.parts().get(plan.inner_panel[0], {})
        inner_w, inner_h = float(_row.get("Width (in)") or 0), float(_row.get("Height (in)") or 0)
    two_faces = inner_h > H / 2
    ix = (front.x1 + gap - front.x0) if two_faces else 0.0      # the inner view's origin, right of the closed-door view
    sx = ix + front.x1 + gap - side.x0                   # side view's origin: gap right of the last front view
    side_parts = []                                      # parts in a side wall's cutout (LAY-050): profile on the front view, face on the side view
    for label, cats, which, v in getattr(plan, "side", ()):
        side_parts.append((label, cats[0], which, v, _wall_profile(cats[0], which)))
    grow_r = max((-p.x0 for _, _, w, _, p in side_parts if w == "RIGHT"), default=0.0)
    sx += grow_r                                         # the side view moves clear of what stands out of the right side
    x_lo, x_hi = min(front.x0, top.x0), max(front.x1, top.x1, sx + side.x1)
    lefts = [p for _, _, w, _, p in side_parts if w == "LEFT"]
    lsx = None                                           # a left side view, left of the front view, when a part is in the left wall
    if lefts:
        out_l = max(-p.x0 for p in lefts)                # how far the parts stand out of the left wall
        lsx = bx - out_l - gap + side.x0                 # the mirrored side view's right edge (-side.x0) that far left of the body
        x_lo = min(x_lo, lsx - side.x1, bx - out_l - 0.5)
    x_lo = min([x_lo] + [bx - (-p.x0) - 0.5 for p in lefts])
    y_lo, y_hi = min(front.y0, side.y0), max(front.y1, ty + top.y1, side.y1)
    bottom = getattr(plan, "bottom", [])
    if bottom:                                           # LAY-049: the top view turned over, door side up, under the front view
        bot = type(top)([[(u, -v) for u, v in line] for line in top.lines], hidden=top.hidden)
        bty = front.y0 - gap - bot.y1
        bb = bot.body(W, D)                              # w is measured from the door face, not the handles past it (Saginaw)
        door_w = bb[3] if bb else bot.y1
        y_lo = min(y_lo, bty + bot.y0)
    k = min(560 / (y_hi - y_lo), 820 / (x_hi - x_lo))   # points per inch, all three views fit
    scale = k / 72
    X0 = (1224 - (x_hi - x_lo) * k) / 2
    Ytop = 50.0

    def X(x):
        return X0 + (x - x_lo) * k

    def Y(y):
        return Ytop + (y_hi - y) * k

    top.draw(sh, X(tx), Y(ty), scale, hidden_dashed=True)     # the closed door: what the maker draws in HIDDEN is dashed
    front.draw(sh, X(0), Y(0), scale, hidden_dashed=True)
    if two_faces:                                        # the outer door open: the enclosure's body alone, with none of the door's
        x_, y_ = X(ix + bx), Y(by)                       # own parts (handle, hinges, print pocket): those are on the closed-door view
        sh.rect(x_, y_, x_ + W * k, y_ + H * k)
    side.draw(sh, X(sx), Y(0), scale, hidden_dashed=True)
    if lsx is not None:                                  # the left side view: the right one mirrored, the door on its right
        lside = type(side)([[(-u, v) for u, v in line] for line in side.lines], hidden=side.hidden)
        lside.draw(sh, X(lsx), Y(0), scale, hidden_dashed=True)
    if bottom:
        bot.draw(sh, X(tx), Y(bty), scale, hidden_dashed=True)
        sh.text("BOTTOM VIEW", X(tx + bx + W / 2), Y(bty + bot.y0) + 14, size=LABEL, align="c")
    sbody = side.body(D, H)                              # the side view's body: depth front to back, as TAS dimensions it (DRW-007)
    sbx = sbody[0] if sbody else 0.0                     # (a drawing whose origin is not the body's front face: Saginaw's)
    for text, x, y in (("TOP VIEW", X(tx + bx + W / 2), Y(ty + top.y0) + 14),
                       ("FRONT VIEW" + (", DOOR CLOSED" if two_faces else ""), X(bx + W / 2), Y(front.y0) + 18),
                       *((("INNER DOOR, OUTER DOOR OPEN", X(ix + bx + W / 2), Y(front.y0) + 18),) if two_faces else ()),
                       ("RIGHT SIDE VIEW", X(sx + sbx + D / 2), Y(side.y0) + 18)):
        sh.text(text, x, y, size=LABEL, align="c")
    if lsx is not None:
        lbx = lsx - (sbody[2] if sbody else side.x1)     # the left view's body: the right view's mirrored
        sh.text("LEFT SIDE VIEW", X(lbx + D / 2), Y(side.y0) + 18, size=LABEL, align="c")
        _dim_h(sh, X(lbx), Y(side.y1) - 10, D * k, str(D))
    _dim_h(sh, X(bx), Y(ty + top.y1) - 10, W * k, str(W))
    _dim_v(sh, X(x_lo) - 22, Y(by), H * k, str(H))
    _dim_h(sh, X(sx + sbx), Y(side.y1) - 10, D * k, str(D))

    rb = max(3.0, min(pl.BALLOON_R, 0.4 * k))            # balloons about 0.8 in across at the sheet's scale, as Titan's (DRW-022)
    off = [0.0]                                          # which front view parts are placed on: 0 the closed door, ix the inner

    def at(u, v):                                        # inches from the body's top-left corner (the door's)
        return X(off[0] + bx + u), Y(by) + v * k

    off[0] = ix                                          # what is inside is seen with the door open

    for label, cats, where in plan.inside:
        u, v = _position(where, W, H)
        f = _inside(cats[0])
        if where.strip().upper() in ("TOP", "TOP LEFT", "TOP RIGHT") or v < f.height / 2 + HANG:
            v = HANG + f.height / 2                      # hung from the inside top, as TAS draws the light (HOFL MPP ENC)
        for c in cats:
            _inside(c).draw(sh, *at(u, v), scale, anchor="center", dashed=True)
        pl.balloon(sh, *at(u + f.width / 2 + 0.8, v), items.get(cats[0]), r=rb)
    if plan.inner_panel:                                 # the surface behind (or on) the door, and the note that the door is off
        cat_i, where_i = plan.inner_panel
        row = library.parts().get(cat_i, {})
        wi, hi = inner_w, inner_h
        ui, vi = _position(where_i, W, H) if where_i.strip() else ((W - wi) / 2, (H - hi) / 2)
        x0, y0 = at(ui, vi)
        sh.rect(x0, y0, x0 + wi * k, y0 + hi * k)        # the panel alone: its hinge and mounting brackets are not drawn, as on the SUB sheet
        pl.balloon(sh, *at(ui - 1.1, vi + 3.0), items.get(cat_i), r=rb)
    devices = [(d, 0.0) for d in plan.door] + [(d, ix) for d in plan.inner]
    for (label, cats, where), face in devices:
        off[0] = face
        spots = [(*_position(w_, W, H), c_) for (_, c_, w_), f_ in devices if f_ == face]
        u, v = _position(where, W, H)
        widest = max(pl._fp(c).width for c in cats)
        tallest = max(pl._fp(c).height for c in cats)
        kind = str(library.parts().get(cats[0], {}).get("Kind") or "").upper()
        if kind in ("NAMEPLATE", "KNOCKOUT", "LABEL"):            # what it says is what it is: the wording inside, a knockout dashed
            pl._fp(cats[0]).draw(sh, *at(u, v), scale, anchor="center", dashed=(kind == "KNOCKOUT"))
            words = f"{label} KNOCKOUT" if kind == "KNOCKOUT" else label
            size = min(max(3.0, 0.5 * k), widest * k * 0.85 / max(len(words) * 0.72, 1))
            x, y = at(u, v)
            sh.text(words, x, y - size * 0.4, size=size, align="c")
            pl.balloon(sh, at(u + widest / 2, v)[0] + rb + 0.15 * k, y, items.get(cats[0]), r=rb)
            continue
        for c in cats:
            pl._fp(c).draw(sh, *at(u, v), scale, anchor="center")
        operator = widest <= 2.3 and tallest <= 2.3      # a 30 mm device: a square legend plate round it (DRW-025)
        letter = 0.2 * k                                 # lettering about 0.14 in high at the sheet's scale (Titan: 0.17), never a fixed size
        if label and operator:
            x0, y0 = at(u - PLATE / 2, v - PLATE / 2 - 0.2)
            sh.rect(x0, y0, x0 + PLATE * k, y0 + PLATE * k)
            lines = _legend(label, PLATE * k * 0.92, letter)
            size = min(letter, *(PLATE * k * 0.92 / max(len(s_) * 0.62, 1) for s_ in lines))
            for n, line in enumerate(lines):
                sh.text(line, x0 + PLATE * k / 2, y0 + 0.07 * k + n * size * 1.15, size=size, align="c")
        elif label:                                      # a nameplate above anything larger, sized to its words
            lines = _legend(label, max(widest, 3.0) * k, letter)
            w = max(max(len(s_) for s_ in lines) * letter * 0.66 + 0.3 * k, 1.2 * k)
            hgt = (0.22 + 0.2 * len(lines)) * k
            x, y = at(u, v - tallest / 2 - 0.25 - hgt / k / 2)
            sh.rect(x - w / 2, y - hgt / 2, x + w / 2, y + hgt / 2)
            for n, line in enumerate(lines):
                sh.text(line, x, y - hgt / 2 + 0.1 * k + n * letter * 1.15, size=letter, align="c")
        if any(abs(v2 - v) < 0.5 and 0 < u2 - u < 4.0 and c2 == cats for u2, v2, c2 in spots):
            continue                                     # a row of one part: the last of them carries the balloon
        beside = any(abs(v2 - v) < 0.5 and 0 < u2 - u < 4.0 for u2, v2, _ in spots)     # another part stands to its right
        xb, yb = at(u + (PLATE / 2 if operator else widest / 2), v)     # clear of the plate by the balloon's own size, on any scale
        if beside:                                       # then under its own plate, where there is room on a 3 in grid
            xb, yb = at(u, v + (PLATE / 2 if operator else tallest / 2))
            for i, c in enumerate(cats):
                pl.balloon(sh, xb + i * (2 * rb + 1), yb + rb + 0.15 * k, items.get(c), r=rb)
            continue
        for i, c in enumerate(cats):
            pl.balloon(sh, xb + rb + 0.15 * k, yb + i * (2 * rb + 1), items.get(c), r=rb)
    off[0] = 0.0
    for label, c, which, v, prof in side_parts:      # in a side wall's cutout (LAY-050)
        # Front view: the part's profile with its mounting face on the wall, what stands outside solid and what is
        # inside the wall dashed (behind the closed door); the drawing's x = 0 is that face (TAS CAD side views).
        wall = 0.0 if which == "LEFT" else W
        x0, y0 = at(wall, v)
        prof.draw(sh, x0, y0 + (prof.y0 + prof.y1) / 2 * k, scale, hidden_dashed=True)
        out = -prof.x0                                   # how far it stands out of the wall
        xo = at(wall + (-out / 2 if which == "LEFT" else out / 2), v - prof.height / 2 - 0.6)
        if library.get(c, "Kind") == "HOLE":            # a hole TAS cuts: lettered beside the left side view's hole, no balloon
            lx = (lsx - (sbody[2] if sbody else side.x1) if which == "LEFT" else sx + sbx) + D / 2
            sh.text(label, X(lx), Y(by) + (v - prof.height / 2 - 0.5) * k, size=LABEL, align="c")
        else:
            sh.text(label, xo[0], xo[1] - 0.2 * k, size=0.2 * k, align="c")
        pl.balloon(sh, x0 + (-1 if which == "LEFT" else 1) * (out * k + rb + 0.15 * k), y0, items.get(c), r=rb)
        # Side view of that wall: the face the part shows outside (its front view), centred front to back.
        face = pl._fp(c)
        cx = (lsx - (sbody[2] if sbody else side.x1) if which == "LEFT" else sx + sbx) + D / 2
        face.draw(sh, X(cx), Y(by) + v * k, scale, anchor="center")
    for label, cats, where in plan.top:              # on top of the enclosure, on the top view
        t = (where or "CENTER").strip().upper()
        u = {"LEFT": 4.0, "RIGHT": W - 4.0, "CENTER": W / 2}.get(t)
        u = float(t) if u is None else u
        cx, cy = X(tx + bx + u), Y(ty + (top.y0 + top.y1) / 2)     # centred front to back on the top view
        for c in cats:
            f = pl._fp(c)
            f.draw(sh, cx, cy, scale, anchor="center")
        f = pl._fp(cats[0])
        pl.balloon(sh, cx + (f.width / 2 + 0.8) * k, cy - (f.height / 2 + 0.6) * k, items.get(cats[0]), r=rb)
    for label, cats, where in bottom:                # through the bottom, on the bottom view (LAY-049)
        u, w = (float(x) for x in where.split(","))
        cx, cy = X(tx + bx + u), Y(bty + door_w - w)
        f = pl._fp(cats[0])
        for c in cats:
            pl._fp(c).draw(sh, cx, cy, scale, anchor="center")
        if library.get(cats[0], "Kind") == "HOLE" and label:   # a hole TAS cuts: lettered, no balloon (it is not bought)
            sh.text(label, cx, cy + (f.height / 2 + 0.4) * k + LABEL, size=LABEL, align="c")
    for label, cats, where in bottom:                # what stands out of the bottom, seen from the front and the right side
        prof = _bottom_profile(cats[0])
        if prof is None:
            continue
        u, w = (float(x) for x in where.split(","))
        prof.draw(sh, X(bx + u), Y(by - H), scale, hidden_dashed=True)
        if sbody:
            prof.draw(sh, X(sx + sbx + w), Y(sbody[1]), scale, hidden_dashed=True)
    seen = set()
    for label, cats, where in bottom:                # one balloon per catalog, beside the first of them
        if cats[0] in seen:
            continue
        seen.add(cats[0])
        u, w = (float(x) for x in where.split(","))
        f = pl._fp(cats[0])
        side = 1 if u < W / 2 else -1                # beside the part on the side toward the middle of the bottom, clear of
        pl.balloon(sh, X(tx + bx + u) + side * ((f.width / 2 + 0.4) * k + rb), Y(bty + door_w - w),   # the walls: a 3 in hub
                   items.get(cats[0]), r=rb)         # 2 in from the wall put it on the corner (Payzone 2026-12-03)
    pl.balloon(sh, *at(W + 1.0, 3.0), items.get(cat), r=rb)


def _dim_h(sh, x, y, length, text):
    sh.line(P(x, y), P(x + length, y))
    sh.line(P(x, y - 4), P(x, y + 4))
    sh.line(P(x + length, y - 4), P(x + length, y + 4))
    sh.text(text, x + length / 2, y - 8, size=4.86, align="c")


def _dim_v(sh, x, y, length, text):
    sh.line(P(x, y), P(x, y + length))
    sh.line(P(x - 4, y), P(x + 4, y))
    sh.line(P(x - 4, y + length), P(x + 4, y + length))
    sh.text(text, x - 12, y + length / 2 - 2.4, size=4.86)


def _bottom_profile(cat):
    """The side profile of a part through the bottom (a conduit hub: LAY-049), from its side view (<drawing>_SD), stood
    upright with the origin on the bottom's outside face and the centre line on x = 0: the hub body below the bottom,
    solid, the locknut side inside the wall, dashed. The Myers drawings put the hub body at x > 0 (MYERS/SSTC 1_SD,
    ST8_SD: Matt 2026-12-03, Payzone data box "need a side view also"). None with no side view (a hole)."""
    path = library.footprint(cat)
    prof = fp.load(path.replace("_FNT", "_SD")) if path and "_FNT" in path else None
    if prof is None or library.get(cat, "Kind") == "HOLE":
        return None
    lines = [[(py, -px) for px, py in line] for line in prof.lines]
    inside = {i for i, line in enumerate(prof.lines) if sum(px for px, _ in line) / len(line) < -0.05}
    return type(prof)(lines, hidden=inside)


def _wall_profile(cat, which):
    """The profile of a part set in a side wall's cutout (filter fan, exhaust grille, air conditioner: LAY-050),
    from its TAS side view (<drawing>_SD). Those drawings put x = 0 on the wall's outside face, what stands out of
    the enclosure at x < 0 and what goes through the cutout at x > 0 (HF09, HG09, G28 SERIES_SD). Mirrored for the
    right wall so the outside faces out on both; the lines inside the wall are marked hidden, drawn dashed. With no
    side view, a box of the part's height standing 6 in out of the wall."""
    path = library.footprint(cat)
    prof = fp.load(path.replace("_FNT", "_SD")) if path and "_FNT" in path else None
    if prof is None:
        b = fp.box(6.0, pl._fp(cat).height)
        prof = type(b)([[(u - 6.0, v) for u, v in line] for line in b.lines])
    lines = prof.lines if which == "LEFT" else [[(-u, v) for u, v in line] for line in prof.lines]
    sign = 1 if which == "LEFT" else -1
    inside = {i for i, line in enumerate(lines) if sign * sum(u for u, _ in line) / len(line) > 0.05}
    return type(prof)(lines, hidden=inside)
