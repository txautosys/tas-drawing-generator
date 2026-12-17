"""The design rules: what a panel's parts should be, worked out from tables.

One module, used three ways (artifacts/plans/2b-design.md): to design a new panel (the answers become
its parts), to check an existing one (the answers are compared with what was drawn: check_branch), and
to quote (the same answers, stopped at the BOM). A rule is written here once, as a function that says
what something should be, and never inside a drawing routine or a checker.

Nothing here is a formula of ours. Every number comes from a row of Library/Sizing.xlsx, which names its
source (the code table, the maker's selection guide, or a TAS package where a part was used) and who at
TAS checked it; every answer carries the rows it used, so a reviewer can follow it. A load the tables do
not cover raises NotCovered: it is reported, never estimated.

Sizing tab (Table, Key, Value, Unit, Source, Checked): single-value tables.
    FLC 460V 3PH, FLC 115V 1PH   horsepower -> full-load amps
    AMPACITY CU 75C              wire size (AWG) -> amps
    RULE                         named factors: CONDUCTOR (1.25: a motor's conductors, of its full-load amps);
                                 OVERLOAD (1.15: the highest an overload may be set, of full-load amps)
Ranges tab (Kind, Family, Catalog, Min (A), Max (A), Source, Checked): parts picked by current.
    PROTECTOR   a motor protector: its overload setting range must include the motor's full-load amps
    CONTACTOR   Max is its motor (AC-3) rating at 480V
A blank Min is a range not yet entered from the maker's guide: such a part can be checked (amps above its
Max) but is not picked for a new design.
"""
from fractions import Fraction
from functools import lru_cache

import store
from project import text


class NotCovered(ValueError):
    """The tables have no answer for this: say so, with what was asked."""


def _number(v):
    return float(Fraction(text(v))) if text(v) else None


@lru_cache(maxsize=None)
def _tables():
    out = {}
    for r in store.tab("Sizing"):
        out.setdefault(text(r["Table"]).upper(), {})[text(r["Key"]).upper()] = r
    return out


@lru_cache(maxsize=None)
def _ranges():
    return [r for r in store.tab("Ranges") if text(r["Catalog"])]


def _row(table, key):
    r = _tables().get(table, {}).get(text(key).upper())
    if r is None:
        raise NotCovered(f"{table} has no row for {key} (Library/Sizing.xlsx)")
    return r


def _cite(r, what):
    """One line of working: the value, where it is from, and whether TAS has checked the row."""
    return f"{what}: {text(r['Source'])}" + ("" if text(r.get("Checked")) else " (not yet checked by TAS)")


def _hp(hp):
    f = float(Fraction(text(hp)))
    return str(int(f)) if f == int(f) else str(f)


def flc(hp, volts=480, phases=3):
    """(full-load amps, working) of a motor from the code tables: 460V three-phase covers 440 to 480V, 115V
    single-phase covers 110 to 120V."""
    if phases == 3 and 440 <= volts <= 480:
        table = "FLC 460V 3PH"
    elif phases == 1 and 110 <= volts <= 120:
        table = "FLC 115V 1PH"
    else:
        raise NotCovered(f"no full-load current table for {volts}V {phases}-phase (Library/Sizing.xlsx)")
    r = _row(table, _hp(hp))
    amps = _number(r["Value"])
    return amps, [_cite(r, f"{_hp(hp)} HP at {volts}V {phases}-phase is {amps:g} A")]


AWG = ["14", "12", "10", "8", "6", "4", "3", "2", "1", "1/0", "2/0", "3/0", "4/0"]    # smallest first


def conductor(amps):
    """(wire size, working): the smallest copper conductor whose ampacity is at least the rule's share of the
    motor's full-load amps."""
    rule = _row("RULE", "CONDUCTOR")
    need = amps * _number(rule["Value"])
    for size in AWG:
        r = _tables().get("AMPACITY CU 75C", {}).get(size)
        if r is not None and _number(r["Value"]) >= need:
            return size, [_cite(rule, f"conductors carry {_number(rule['Value']):g} x {amps:g} A = {need:g} A"),
                          _cite(r, f"{size} AWG carries {_number(r['Value']):g} A")]
    raise NotCovered(f"AMPACITY CU 75C has no conductor for {need:g} A (Library/Sizing.xlsx)")


def bigger(a, b):
    """True when wire size a is at least as large as b."""
    return AWG.index(text(a).upper().replace("AWG", "").strip()) >= AWG.index(text(b).upper().replace("AWG", "").strip())


def part_range(catalog):
    """(kind, min amps or None, max amps, row) of a part picked by current; None when the Ranges tab has not got it."""
    for r in _ranges():
        if text(r["Catalog"]) == catalog:
            return text(r["Kind"]).upper(), _number(r["Min (A)"]), _number(r["Max (A)"]), r
    return None


def select(kind, amps, family=""):
    """(catalog, working): the smallest part of a kind (and family) whose entered range includes the current."""
    fits = [(_number(r["Max (A)"]), r) for r in _ranges()
            if text(r["Kind"]).upper() == kind and (not family or text(r["Family"]).upper() == family.upper())
            and text(r["Min (A)"]) and _number(r["Min (A)"]) <= amps <= _number(r["Max (A)"])]
    if not fits:
        raise NotCovered(f"no {kind}{' ' + family if family else ''} with an entered range that includes {amps:g} A "
                         "(Library/Sizing.xlsx, Ranges)")
    top, r = min(fits, key=lambda f: f[0])
    return text(r["Catalog"]), [_cite(r, f"{text(r['Catalog'])} covers {_number(r['Min (A)']):g} to {top:g} A")]


def check_branch(tag, hp, volts, phases, stated_flc=None, protector="", contactor="", wire=""):
    """What the tables say against what a motor branch was drawn with: [finding]. Each is one sentence naming the
    motor, what is drawn, and what the tables give. Parts the Ranges tab has not got are not judged."""
    out = []
    try:
        amps, _ = flc(hp, volts, phases)
    except NotCovered as e:
        return [f"{tag}: not checked: {e}"]
    if stated_flc and abs(stated_flc - amps) > 0.05:
        out.append(f"{tag}: drawn {stated_flc:g} A FLC; the table gives {amps:g} A for {_hp(hp)} HP at {volts}V")
    for label, catalog in (("protector", protector), ("contactor", contactor)):
        got = part_range(catalog) if catalog else None
        if not got:
            continue
        _, low, high, _ = got
        if amps > high:
            out.append(f"{tag}: {amps:g} A FLC is above {label} {catalog}'s {high:g} A")
        elif label == "protector" and low is not None and amps < low:
            # the overload may be set a little above full-load amps (RULE OVERLOAD); past that it does not protect
            rule = _tables().get("RULE", {}).get("OVERLOAD")
            limit = _number(rule["Value"]) if rule else 1.0
            if low > amps * limit + 0.005:
                out.append(f"{tag}: {label} {catalog}'s lowest setting, {low:g} A, is {low / amps:.0%} of its {amps:g} A FLC"
                           + (f" (limit {limit:.0%}: {text(rule['Source'])})" if rule else ""))
    if wire:
        size, _ = conductor(amps)
        if not bigger(wire, size):
            out.append(f"{tag}: {wire} AWG conductors; {amps:g} A FLC needs {size} AWG")
    return out


def common(circuits, sizes):
    """Common parts before exact fits (Matt 2026-11-11): one size for as many circuits as it may serve.
    circuits: {name: (least, most)}, the smallest and largest rating each circuit allows; sizes: the ratings
    that can be bought. Returns {name: size}, using as few different sizes as serve every circuit; among
    equals the smaller size. A circuit no size fits raises NotCovered."""
    todo = dict(circuits)
    for name, (least, most) in todo.items():
        if not any(least <= s <= most for s in sizes):
            raise NotCovered(f"{name}: no size between {least:g} and {most:g} A among {sorted(sizes)}")
    out = {}
    while todo:
        best = max(sorted(sizes), key=lambda s: sum(1 for least, most in todo.values() if least <= s <= most))
        for name in [n for n, (least, most) in todo.items() if least <= best <= most]:
            out[name] = best
            del todo[name]
    return out
