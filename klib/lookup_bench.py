"""Đo lại riêng tra cứu và đối chiếu gợi ý từng thế với bảng trước tối ưu."""

import json, time, sqlite3
from contextlib import closing
from statistics import median
from . import OUT, save
from .audit import require
from .knowledge import hints, opening_index


def measure(directory):
    report = json.loads((directory / "report.json").read_text())
    tb = json.loads((OUT / "krk.json").read_text())
    test = {}
    with closing(
        sqlite3.connect((OUT / "knowledge.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        for group in ("opening", "klib", "profile"):
            rows = [r for r in report["samples"] if r["group"] == group]
            opening_index.cache_clear()
            elapsed = []
            for turn in range(6):
                for r in rows:
                    key = f"{group}-{r['game']}-{r['ply']}.json"
                    data = json.loads((directory / key).read_text())["spec"]
                    t = time.monotonic()
                    result = hints(
                        db,
                        data["fen"],
                        data["history"],
                        r["profile"],
                        tb,
                        book_only=group == "opening",
                    )
                    elapsed.append(1000 * (time.monotonic() - t))
                    require(result == r["hints"], "Gợi ý thay đổi")
            test[group] = dict(
                before_ms=median(r["lookup_ms"] for r in rows),
                cold_ms=elapsed[0],
                warm_ms=median(elapsed[len(rows) :]),
                warm_checks=len(elapsed) - len(rows),
            )
    save(directory / "lookup.json", test)
    return test


if __name__ == "__main__":
    print(measure(OUT / "compared"))
