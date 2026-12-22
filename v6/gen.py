"""V6: sinh mã three.js bằng Claude API (có trần chi phí). Dùng: python -m v6.gen units clips field"""
import re, sys, threading
from pathlib import Path
from . import claude_api as api

V6 = Path(__file__).parent
REF, JS, PR = V6 / "ref", V6 / "web/battle/js", V6 / "prompts"


def fill(template):
    def sub(m):
        name = m.group(1)
        p = JS / name if (JS / name).exists() and name in ("rigs6.js", "util.js") else REF / name
        return p.read_text()
    return re.sub(r"\{\{([\w.]+)\}\}", sub, template)


JOBS = {
    "units": ("system_units.md", "task_units.md", "units.js", 120000),
    "clips": ("system_units.md", "task_clips.md", "clips6.js", 100000),
    "field": ("system_field.md", "task_field.md", "battlefield.js", 90000),
}


EFFORT = {"clips": "medium", "field": "medium", "units": "medium"}


def run(job, extra=""):
    sysf, taskf, out, mx = JOBS[job]
    system = fill((PR / sysf).read_text())
    task = (PR / taskf).read_text() + extra
    r = api.ask("code", system, task, max_tokens=mx, effort=EFFORT.get(job, "high"), label=f"v6_gen_{job}")
    m = re.search(r"```(?:js|javascript)\n(.*?)```", r.text, re.S)
    code = m.group(1) if m else r.text
    if not code.strip():
        raise RuntimeError(f"{job}: không có mã (stop={r.stop_reason})")
    (JS / out).write_text(code)
    print(job, out, len(code.splitlines()), "lines", f"${r.cost_usd:.3f}", "cached" if r.cached else "", r.stop_reason, flush=True)


if __name__ == "__main__":
    ts = [threading.Thread(target=run, args=(j,)) for j in sys.argv[1:]]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print(api.summary())
