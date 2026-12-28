"""Alter only in-memory input. No file in this checkout is modified."""
from unittest.mock import patch
import json
from pathlib import Path
import recount

if __name__ == "__main__":
    recount.covered = recount.partial()
    recount.rows, recount.five = recount.all_six()
    for order, active, key in [(18,12,"minima"),(19,12,"lower"),
                               (20,13,"minima"),(21,13,"lower")]:
        filename = ("a" if order < 20 else f"n{order}-a") + str(active) + ".json"
        here = Path(__file__).parent
        folder = here / "earlier" / str(order) if order < 20 else here.parent / "data"
        original = json.loads((folder / filename).read_text())
        if key == "minima":
            name = sorted(original[key])[0]
            original[key][name] += 1
            reason = "minima disagree"
        else:
            original[key] -= 1
            reason = "comparison failed"
        try:
            with patch.object(Path, "read_text", return_value=json.dumps(original)):
                recount.recompute(order,active)
        except ValueError as exc:
            if str(exc) != f"{order}/{active} {reason}":
                raise
            print(f"Rejected altered {key} at {order}/{active}")
        else:
            raise RuntimeError(f"Missed alteration at {order}/{active}")
