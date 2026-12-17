"""Where the generator finds what it reads, so one copy of the code serves a folder on a PC and a
server alike. Each is an environment variable; unset, it is the place it has always been.

    TAS_LIBRARY      the part library's workbooks (Parts, Terminals, Panels)   <repo>/Library
    TAS_FOOTPRINTS   the footprint drawings, by the Parts row's Footprint       the library folder
    TAS_STANDARDS    the standards (qc.py reads each entry's Rule or Guideline) <repo>/standards
    TAS_TITLE_FONT   the title block's font file (Tahoma)                       Windows' copy
"""
import os
from pathlib import Path

ROOT = Path(__file__).parent.parent
LIBRARY = Path(os.environ.get("TAS_LIBRARY") or ROOT / "Library")
FOOTPRINTS = Path(os.environ.get("TAS_FOOTPRINTS") or LIBRARY)
STANDARDS = Path(os.environ.get("TAS_STANDARDS") or ROOT / "standards")
TITLE_FONT = os.environ.get("TAS_TITLE_FONT") or "C:/Windows/Fonts/tahoma.ttf"

# The part library and panel record in a database (the server) instead of the workbooks in LIBRARY:
#   TAS_DATABASE_URL   postgresql://user:password@host:port/database      unset: the workbooks
DATABASE = os.environ.get("TAS_DATABASE_URL") or None

# A folder to keep read footprint drawings in, so a drawing is read from its DXF once and not on every build
# (a third of a build's time):
#   TAS_CACHE          a folder the process may write to                    unset: no cache
CACHE = Path(os.environ["TAS_CACHE"]) if os.environ.get("TAS_CACHE") else None
