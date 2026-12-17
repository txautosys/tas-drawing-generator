"""Importing this puts the generator's modules (settings, store, library, api ...) on the path, as its own
command lines do: `from . import generator`, then `import store`."""
import sys
from pathlib import Path

HERE = Path(__file__).parent.parent / "generator"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
