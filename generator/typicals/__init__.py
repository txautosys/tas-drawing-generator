"""Point typicals: one file per way of wiring a point. The Points tab's Type column picks
the typical, so changing one file changes only the points of that type."""
from . import ai_2w, ao_2w, di_dist, di_dry, do_coil, do_dry, do_relay

TYPICALS = {
    "DI-DRY": di_dry,
    "DI-DIST": di_dist,
    "DO-RELAY": do_relay,
    "DO-DRY": do_dry,
    "DO-COIL": do_coil,
    "AI-2W": ai_2w,
    "AO-2W": ao_2w,
}
