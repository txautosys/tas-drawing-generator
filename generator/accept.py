"""Keep what is right from being changed by accident: record a drawn package as shown or accepted, and after any
later change say which of its sheets differ.

    python generator/accept.py "<package>.pdf"              record the package as it is now (beside it, .accepted.json)
    python generator/accept.py "<package>.pdf" --check      which sheets changed since it was recorded, and how

Work a job like this: draw, look at every sheet, show the user, record. Make one change, redraw, --check: every
sheet it names is either the change that was asked for or a mistake. Tell the user each sheet that changed, not
only the one the change was aimed at. Record again when the user has seen the new state. The fingerprint is the
one the golden tests use (tests/fingerprint.py): words, line work and images with coordinates rounded, so a redraw
that changes nothing compares equal.
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))
import fingerprint  # noqa: E402


def main(pdf, check):
    pdf = Path(pdf)
    store = pdf.with_suffix(".accepted.json")
    now = fingerprint.fingerprint(pdf)
    if not check:
        store.write_text(json.dumps({"recorded": datetime.datetime.now().isoformat(timespec="minutes"), "package": now}, indent=1),
                         encoding="utf-8")
        print(f"{pdf.name}: recorded")
        return 0
    if not store.exists():
        sys.exit(f"{pdf.name}: nothing recorded yet (run without --check once the user has seen it)")
    was = json.loads(store.read_text(encoding="utf-8"))
    diffs = fingerprint.differences(now, was["package"])
    if not diffs:
        print(f"{pdf.name}: unchanged since {was['recorded']}")
        return 0
    print(f"{pdf.name}: changed since {was['recorded']}")
    for d in diffs:
        print("  ", d)
    return 1


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--check"]
    if len(args) != 1:
        sys.exit(__doc__)
    sys.exit(main(args[0], "--check" in sys.argv))
