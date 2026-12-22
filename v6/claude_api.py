"""Claude API có trần chi phí cho V6 (port từ covua-clip commentary/claude_client.py, cùng chủ sở hữu).

Quy tắc (xem API_COST.md):
- Khóa đọc từ ANTHROPIC_API_KEY hoặc CLAUDE_API_KEY. Không in, không ghi log, không đưa vào artifact.
- Mọi lần gọi được định giá và ghi vào v6/evidence/api_cost_ledger.jsonl (không có khóa, không có prompt).
- Yêu cầu giống hệt lấy từ cache đĩa cache/v6/claude/, không trả tiền hai lần.
- Trần V6: V6_API_BUDGET_USD (mặc định đọc v6_extra_budget_usd trong api_baseline.json, hiện 40.00) tính riêng trên sổ V6. Trước mỗi lần gọi, ước lượng chi phí
  xấu nhất được "giữ chỗ" dưới khóa tệp; tổng đã chi + đang giữ chỗ + lần gọi mới không được vượt trần,
  kể cả khi nhiều tiến trình gọi song song hoặc SDK thử lại.
- LLM không bao giờ chọn nước cờ. Chỉ viết mã, viết chữ, chấm hình.
"""
from __future__ import annotations

import base64
import fcntl
import hashlib
import json
import os
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "v6" / "evidence" / "api_cost_ledger.jsonl"
BASELINE = ROOT / "v6" / "evidence" / "api_baseline.json"
RESERVE = ROOT / "cache" / "v6" / "claude_reservations.json"
LOCK = ROOT / "cache" / "v6" / "claude.lock"
CACHE_DIR = ROOT / "cache" / "v6" / "claude"

# USD / 1 triệu token (bảng giá API trực tiếp, bản cache 2026-11). cache_write = ghi 5 phút (1,25× giá vào).
PRICING = {
    "claude-opus-5-6": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
}
MODEL_FOR = {
    "architecture": "claude-opus-5-5",
    "code": "claude-opus-5-5",
    "vision_qa": "claude-opus-5-5",
    "review": "claude-sonnet-5-5",
    "simple": "claude-haiku-5-5",
}
# Model có dự phòng phía máy chủ khi bộ lọc an toàn từ chối (fallbacks="default").
FALLBACK = ("claude-opus-5-6", "claude-opus-5-5", "claude-sonnet-5-5")
# HTTP 200 nhưng không có kết quả dùng được: từ chối, hoặc đầu ra không khớp schema.
BAD_STOP = {"refusal": "yêu cầu bị từ chối (refusal)",
            "schema_enforcement_failed": "đầu ra không khớp schema (schema_enforcement_failed)"}
MAX_IMAGE_TOKENS = 4784  # trần token ảnh mỗi ảnh (tầng độ phân giải cao)


class BudgetExceeded(RuntimeError):
    pass


class ApiUnavailable(RuntimeError):
    pass


class Truncated(RuntimeError):
    pass


@dataclass
class Result:
    text: str
    model: str
    usage: dict
    cost_usd: float
    cached: bool
    stop_reason: str


def budget_usd() -> float:
    """Trần sổ V6 (dùng chung cho series Lâm Dịch Tiên): biến môi trường, nếu không có thì đọc api_baseline.json."""
    default = 30.00
    try:
        default = float(json.loads(BASELINE.read_text()).get("v6_extra_budget_usd", default))
    except (OSError, ValueError):
        pass
    try:
        return float(os.environ.get("V6_API_BUDGET_USD", default))
    except ValueError:
        return default


def spent_usd() -> float:
    total = 0.0
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not rec.get("cached"):
                total += float(rec.get("cost_usd", 0.0))
    return round(total, 6)


def price(model: str, usage: dict) -> float:
    p = PRICING.get(model, PRICING["claude-opus-5-5"])
    return (
        usage.get("input_tokens", 0) * p["input"]
        + usage.get("output_tokens", 0) * p["output"]
        + usage.get("cache_creation_input_tokens", 0) * p["cache_write"]
        + usage.get("cache_read_input_tokens", 0) * p["cache_read"]
    ) / 1_000_000


@contextmanager
def _locked():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _reservations() -> dict:
    if RESERVE.exists():
        try:
            data = json.loads(RESERVE.read_text())
        except json.JSONDecodeError:
            data = {}
        # Giữ chỗ quá 2 giờ là của tiến trình đã chết: vẫn tính cho an toàn, chỉ dọn khi quá 24 giờ.
        now = time.time()
        return {k: v for k, v in data.items() if now - v["ts"] < 86400}
    return {}


def _ledger(rec: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def _client():
    import anthropic

    key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
    if not key:
        raise ApiUnavailable("Thiếu ANTHROPIC_API_KEY / CLAUDE_API_KEY")
    base = os.environ.get("CLAUDE_API_BASE_URL", "https://api.anthropic.com")
    return anthropic, anthropic.Anthropic(api_key=key.strip(), base_url=base, max_retries=2, timeout=900)


def image_block(path) -> dict:
    data = Path(path).read_bytes()
    media = "image/png" if str(path).lower().endswith(".png") else "image/jpeg"
    return {"type": "image", "source": {"type": "base64", "media_type": media, "data": base64.standard_b64encode(data).decode()}}


def estimate_input_tokens(system: str, user_content: list) -> int:
    """Cận trên token vào: chữ tính 1 token / 3 ký tự JSON (tiếng Việt thoát thành 6 ký tự), ảnh tính trần."""
    n = len(json.dumps(system)) // 3
    for block in user_content:
        if isinstance(block, dict) and block.get("type") == "image":
            n += MAX_IMAGE_TOKENS
        else:
            n += len(json.dumps(block)) // 3
    return n


def worst_case(model: str, system: str, user_content: list, max_tokens: int) -> float:
    p = PRICING.get(model, PRICING["claude-opus-5-5"])
    return (estimate_input_tokens(system, user_content) * p["cache_write"] + max_tokens * p["output"]) / 1_000_000


def ask(task: str, system: str, content, *, max_tokens: int = 16000, effort: str = "high",
        json_schema: dict | None = None, model: str | None = None, label: str = "", use_cache: bool = True) -> Result:
    model = model or MODEL_FOR.get(task, "claude-haiku-5-5")
    user_content = content if isinstance(content, list) else [{"type": "text", "text": content}]
    request = {
        "model": model,
        "max_tokens": max_tokens,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": user_content}],
        "output_config": {"effort": effort},
    }
    if json_schema is not None:
        request["output_config"]["format"] = {"type": "json_schema", "schema": json_schema}
    key = hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    cache_file = CACHE_DIR / f"{key}.json"
    if use_cache and cache_file.exists():
        c = json.loads(cache_file.read_text())
        _ledger({"ts": time.time(), "task": task, "label": label, "model": c["model"], "cached": True,
                 "usage": c["usage"], "cost_usd": 0.0, "request_sha": key[:16]})
        return Result(c["text"], c["model"], c["usage"], 0.0, True, c["stop_reason"])

    worst = worst_case(model, system, user_content, max_tokens)
    rid = uuid.uuid4().hex
    with _locked():
        res = _reservations()
        held = sum(v["usd"] for v in res.values())
        if spent_usd() + held + worst > budget_usd():
            raise BudgetExceeded(
                f"trần V6 {budget_usd():.2f} USD, đã chi {spent_usd():.4f}, đang giữ chỗ {held:.4f}, lần gọi này tối đa {worst:.4f}"
            )
        res[rid] = {"ts": time.time(), "usd": worst, "label": label}
        RESERVE.write_text(json.dumps(res))
    try:
        anthropic, client = _client()
        t0 = time.time()
        try:
            if model in FALLBACK:  # các model này tự suy nghĩ: không gửi thinking hay budget_tokens
                with client.beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **request) as s:
                    msg = s.get_final_message()
            else:
                with client.messages.stream(**request) as s:
                    msg = s.get_final_message()
        except anthropic.APIStatusError as e:
            raise ApiUnavailable(f"API {e.status_code}: {e.message}") from e
        except anthropic.APIConnectionError as e:
            raise ApiUnavailable("lỗi mạng") from e
        u = msg.usage
        usage = {k: int(getattr(u, k, 0) or 0) for k in
                 ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")}
        served = getattr(msg, "model", model) or model
        cost = price(served, usage)
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        stop = msg.stop_reason or ""
        with _locked():
            _ledger({"ts": time.time(), "task": task, "label": label, "model": served, "cached": False, "usage": usage,
                     "cost_usd": round(cost, 6), "worst_case_usd": round(worst, 6), "stop_reason": stop,
                     "seconds": round(time.time() - t0, 2), "request_sha": key[:16]})
    finally:
        with _locked():
            res = _reservations()
            res.pop(rid, None)
            RESERVE.write_text(json.dumps(res))
    if stop in BAD_STOP:
        raise ApiUnavailable(BAD_STOP[stop])
    if use_cache and stop in ("end_turn", "stop_sequence"):
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps({"text": text, "model": served, "usage": usage, "stop_reason": stop}, ensure_ascii=False))
    return Result(text, served, usage, cost, False, stop)


def ask_json(task: str, system: str, content, schema: dict, **kw):
    r = ask(task, system, content, json_schema=schema, **kw)
    if r.stop_reason == "max_tokens":
        raise Truncated(f"{task}: dừng ở max_tokens")
    return json.loads(r.text), r


def summary() -> dict:
    by: dict = {}
    calls = hits = 0
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            rec = json.loads(line)
            m = by.setdefault((rec.get("task"), rec["model"]), {"calls": 0, "cached": 0, "in": 0, "out": 0, "cost": 0.0})
            if rec.get("cached"):
                m["cached"] += 1
                hits += 1
                continue
            calls += 1
            m["calls"] += 1
            m["in"] += rec["usage"].get("input_tokens", 0) + rec["usage"].get("cache_read_input_tokens", 0) + rec["usage"].get("cache_creation_input_tokens", 0)
            m["out"] += rec["usage"].get("output_tokens", 0)
            m["cost"] = round(m["cost"] + rec["cost_usd"], 6)
    base = json.loads(BASELINE.read_text()) if BASELINE.exists() else {}
    return {"baseline_usd": base.get("spent_before_v6_usd"), "v6_budget_usd": budget_usd(), "v6_spent_usd": spent_usd(),
            "v6_remaining_usd": round(budget_usd() - spent_usd(), 6), "api_calls": calls, "cache_hits": hits,
            "by_task_model": {f"{k[0]}|{k[1]}": v for k, v in by.items()}}


if __name__ == "__main__":
    print(json.dumps(summary(), indent=1, ensure_ascii=False))
