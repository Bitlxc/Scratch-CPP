from tests import scratch_template123_test as case
from tests.verify_template_objects import run, verify as verify_objects


def verify():
    verify_objects(case, 123)


if __name__ == "__main__":
    import sys
    from tests import scratch_record123_test as record

    run(case, 123)
    if "--verify-only" not in sys.argv:
        record.main()
    import json
    from tests.scratch_multi88_test import sha, ROOT

    evidence = json.loads((record.OUT / "record.json").read_bytes())
    assert evidence["passed"] and evidence["sb3"] == sha(
        (ROOT / "ScratchVM.sb3").read_bytes()
    )
    assert evidence["image"] == sha((record.OUT / "Record123.exe").read_bytes())
    assert (record.OUT / "record.cpp").read_text(encoding="utf8") == record.source
    row = evidence["runs"][-1]
    assert (
        row["stdout"] == "22\n-29\n"
        and row["windows"] == 0
        and row["vm"] == ["exited", 0, row["stdout"], "", 0, 0]
    )
