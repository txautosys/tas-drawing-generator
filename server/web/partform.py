"""Reading the form that edits a part: the values as the workbook holds them (numbers as numbers, the rest
as text), and what is wrong with them."""
import math
import re

import library          # only its constants and parse_clearance: its other functions cache the library per process

NUMBERS = ("Width (in)", "Height (in)", "Pitch (in)", "Points", "Plug-in slots")
READ_ONLY = ("Catalog", "Last used", "Used in")        # the build writes the last two; the catalog names the row
NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)$")


def number(raw):
    if not NUMBER.match(raw) or not math.isfinite(float(raw)):
        raise ValueError("must be a number")
    value = float(raw)
    return int(value) if value.is_integer() else value


def placement(raw):
    for item in raw.upper().split(","):
        words = item.split()
        bad = [w for w in words[:1] if w not in library.ZONES] + [w for w in words[1:] if w not in library.MODIFIERS]
        if bad:
            raise ValueError(f"'{bad[0]}' is not known (zones {', '.join(library.ZONES)}; "
                             f"modifiers {', '.join(library.MODIFIERS)})")
    return raw


def clearance(raw):
    if NUMBER.match(raw):
        return number(raw)
    library.parse_clearance(raw)                 # the sides with their inches, as the generator reads them
    if not re.fullmatch(r"(?:\s*(?:ABOVE|BELOW|LEFT|RIGHT)[\s,]+(?:\d+\.?\d*|\.\d+)[\s,]*)+", raw, re.I):
        raise ValueError("must be a number (room below) or sides with their inches: ABOVE n BELOW n LEFT n RIGHT n")
    return raw


def value(column, raw):
    if column in NUMBERS:
        return number(raw)
    if column == "Placement":
        return placement(raw)
    if column == "Clearance (in)":
        return clearance(raw)
    return raw


def parse(form, names, current):
    """(data, errors, typed): the part's data with the form's values in it, {column: what is wrong}, and what
    was typed for each column the form holds. A column the form does not hold is left as it was."""
    data, errors, typed = dict(current), {}, {}
    for name in names:
        if name in READ_ONLY or name not in form:
            continue
        typed[name] = raw = str(form[name]).strip()
        if not raw:
            data.pop(name, None)
            continue
        try:
            data[name] = value(name, raw)
        except ValueError as e:
            errors[name] = str(e)
    return data, errors, typed
