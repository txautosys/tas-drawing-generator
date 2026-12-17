"""Start a project workbook, or add panels to one.

    python generator/new_project.py "<project folder>\\Drawings\\<Job> <Short name>.xlsx" PANEL [PANEL ...]

Creates the workbook with every tab (project.py) when it does not exist, then adds each panel to
the Panels tab with a blank Request form (request.py FIELDS). Panel ids are short and stable
(MPP, POND-RIO): every tab keys its rows by them. Existing panels are left alone.
"""
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).parent))
import project  # noqa: E402
import request  # noqa: E402


def main(path, panels):
    path = Path(path)
    if path.exists():
        wb = openpyxl.load_workbook(path)
        project.ensure_tabs(wb)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        wb = project.new(path)
        print(f"created {path}")
    have = project.panels(wb)
    for panel in panels:
        if panel in have:
            print(f"{panel}: already in the workbook, left alone")
            continue
        wb["Panels"].append([panel] + [None] * (len(project.head(wb["Panels"])) - 1))
        for r in request.blank_rows(panel):
            wb["Request"].append([r.get(h) for h in project.head(wb["Request"])])
        print(f"{panel}: added, with a blank Request form")
    wb.save(path)
    print("next: fill the Project fields and the Request form, then "
          "python generator/request.py <workbook> PANEL")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2:]))
