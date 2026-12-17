"""Convert every DWG in the local footprint library to DXF (LibreDWG), skipping ones already done.

    python generator/lib_convert.py

Library layout: Drawing Generator/Library/<MANUFACTURER>/<drawing>.dwg, with the .dxf beside it.
Prints each drawing's size in inches so a bad conversion stands out.
"""
import subprocess
import sys
from pathlib import Path

import ezdxf
from ezdxf import bbox

import settings

ROOT = Path(__file__).parent.parent
LIBRARY = settings.FOOTPRINTS
DWG2DXF = ROOT / "tools" / "libredwg" / "dwg2dxf.exe"


def convert(dwg):
    dxf = dwg.with_suffix(".dxf")
    if not dxf.exists() or dxf.stat().st_mtime < dwg.stat().st_mtime:
        subprocess.run([str(DWG2DXF), "-y", "-o", str(dxf), str(dwg)], capture_output=True)
    if not dxf.exists():
        return "conversion failed"
    try:
        doc = ezdxf.readfile(dxf)
        ext = bbox.extents(doc.modelspace())
        return f"{ext.size.x:.2f} x {ext.size.y:.2f} in, {len(doc.modelspace())} entities"
    except Exception as e:
        return f"unreadable DXF: {e}"


def main():
    for dwg in sorted(LIBRARY.rglob("*.dwg")):
        print(f"{dwg.relative_to(LIBRARY)}: {convert(dwg)}")


if __name__ == "__main__":
    sys.exit(main())
