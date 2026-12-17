"""Every example, through the command lines, against its golden copy (see conftest.py)."""
import json

import pytest

from conftest import GOLDEN, JOBS
from fingerprint import differences


@pytest.mark.parametrize("job", sorted(JOBS))
def test_job(job, results, request):
    got = results[job]
    path = GOLDEN / f"{job}.json"
    if request.config.getoption("--update-golden"):
        GOLDEN.mkdir(exist_ok=True)
        path.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return
    assert path.exists(), f"no golden copy of {job}: run pytest --update-golden and check what it stores"
    want = json.loads(path.read_text(encoding="utf-8"))
    assert "stderr" not in got, got.get("stderr")
    for name, fp in want.get("packages", {}).items():
        assert name in got["packages"], f"{name} was not written"
        assert not differences(got["packages"][name], fp), f"{name}: {differences(got['packages'][name], fp)}"
    assert got == want
