"""How a card and its strip are named from its rack and slot, in one place: R0S1 the card, R0/S1 its label
over the module, R0S1-DI its terminal strip in the layout plan, TS:R0S1 the strip's tag on the sheets."""
import re

STRIP = re.compile(r"R(\d+)S(\d+)-(DI|DO|AI|AO)")       # a card's strip in the Layout tab: rack, slot, kind


def card(rack, slot):
    return f"R{rack}S{slot}"


def label(rack, slot):
    return f"R{rack}/S{slot}"


def strip(rack, slot, kind):
    return f"{card(rack, slot)}-{kind}"


def key(module):
    """What tells one card's I/O from another's: rack, slot and kind (a Micro800 has DI and DO in one slot)."""
    return module["rack"], module["slot"], module["kind"]
