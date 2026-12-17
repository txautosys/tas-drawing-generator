"""A footprint read from the cache is the footprint read from its drawing."""
import os
import subprocess
import sys

from conftest import REPO

CHECK = """
import sys
sys.path.insert(0, sys.argv[1])
import footprints, settings
from pathlib import Path
drawings = sorted(p.relative_to(settings.FOOTPRINTS).as_posix() for p in settings.FOOTPRINTS.rglob("*.dxf"))[::4]
for d in drawings:
    read = footprints._read(d)
    first = footprints.load(d)                 # read and kept
    footprints.load.cache_clear()
    again = footprints.load(d)                 # taken from the cache
    for f in (first, again):
        assert (f.lines, f.clearance, f.hidden) == (read.lines, read.clearance, read.hidden), d
assert len(list(settings.CACHE.glob("footprint-*.pickle"))) >= len(set(drawings)) * 0.9
print(len(drawings))
"""


def test_cached_footprints_are_the_drawings(tmp_path):
    env = dict(os.environ, TAS_CACHE=str(tmp_path / "cache"), TAS_FOOTPRINTS=str(REPO / "Library"))
    done = subprocess.run([sys.executable, "-c", CHECK, str(REPO / "generator")], env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-2000:]
    assert int(done.stdout.strip()) > 20
