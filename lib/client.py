"""Chat clients. Stdlib only.

chat(): OpenAI-compatible endpoints (Ollama Cloud, OpenRouter).
openclaw_chat(): one `openclaw agent` turn, the path an OpenClaw deployment's own
jobs take, so subscription models (OpenAI via Codex login, Claude via a Max
login) can be measured with the deployment's system prompt, tools and thinking.
"""
import json
import subprocess
import time
import uuid
import urllib.error
import urllib.request

from .checks import strip_think


# Recorded in run.json, so a run says what it sent rather than what was assumed.
DEFAULT_TEMPERATURE = 0.2


class ClientError(Exception):
    def __init__(self, kind, detail):
        super().__init__(f"{kind}: {detail}")
        self.kind = kind
        self.detail = detail


def _parse_response(payload):
    choices = payload.get("choices")
    if not choices:
        raise ClientError("json", f"no choices in response: {json.dumps(payload)[:200]}")
    msg = choices[0].get("message", {})
    finish = choices[0].get("finish_reason")
    content, inline_reasoning = strip_think(msg.get("content") or "")
    field_reasoning = (msg.get("reasoning") or "").strip()
    parts = [p for p in (field_reasoning, inline_reasoning) if p]
    usage = payload.get("usage") or {}
    cost = usage.get("cost")
    return {
        "content": content,
        "reasoning": "\n".join(parts),
        "finish_reason": finish,
        "usage": {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        },
        # What actually answered. A router may serve a different model or
        # provider than the one asked for; the run records it, never assumes.
        "served_model": payload.get("model"),
        "served_provider": payload.get("provider"),
        # Billed cost when the endpoint reports it (OpenRouter with usage
        # accounting); None means fall back to the RATES estimate.
        "cost": float(cost) if isinstance(cost, (int, float)) else None,
    }


def chat(base_url, model, messages, *, api_key="ollama", timeout_s=120.0,
         max_tokens=700, temperature=DEFAULT_TEMPERATURE, extra_body=None):
    """extra_body: provider-specific request fields merged into the body, e.g.
    OpenRouter's {"provider": {...}, "usage": {"include": true}}."""
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {"model": model, "messages": messages, "max_tokens": max_tokens,
               "temperature": temperature}
    payload.update(extra_body or {})
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    })
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode()[:200]
        except Exception:
            pass
        raise ClientError("http", f"status {e.code} {detail}") from e
    except urllib.error.URLError as e:
        raise ClientError("timeout" if "timed out" in str(e) else "http", str(e)) from e
    except json.JSONDecodeError as e:
        raise ClientError("json", str(e)) from e
    result = _parse_response(payload)
    result["latency_s"] = time.monotonic() - start
    return result


def openclaw_chat(model, messages, *, thinking=None, timeout_s=600.0, max_tokens=None,
                  openclaw_bin="openclaw", agent="main", run=subprocess.run, **_ignored):
    """One fresh-session `openclaw agent --json` turn. max_tokens and temperature
    are the deployment's own; a turn answered by a fallback model is an error,
    because it would score the wrong model."""
    prompt = "\n\n".join(m["content"] for m in messages if m.get("role") == "user")
    argv = [openclaw_bin, "agent", "--agent", agent,
            "--session-key", f"agent:{agent}:model-bench-{uuid.uuid4().hex[:12]}",
            "--message", prompt, "--json", "--timeout", str(int(timeout_s)), "--model", model]
    if thinking:
        argv += ["--thinking", thinking]
    start = time.monotonic()
    try:
        proc = run(argv, capture_output=True, text=True, timeout=timeout_s + 60)
    except subprocess.TimeoutExpired as e:
        raise ClientError("timeout", f"openclaw agent exceeded {timeout_s + 60:.0f}s") from e
    if proc.returncode:
        raise ClientError("http", f"openclaw agent exited {proc.returncode}: {proc.stderr[-200:]}")
    out = proc.stdout or ""
    try:
        outer = json.loads(out[out.index("{"):])  # log lines may precede the JSON
    except ValueError as e:
        raise ClientError("json", f"no JSON in openclaw output: {out[:200]!r}") from e
    result = outer.get("result") or {}
    meta = result.get("meta") or {}
    trace = meta.get("executionTrace") or {}
    served = "/".join(x for x in (trace.get("winnerProvider"), trace.get("winnerModel")) if x)
    # Compare model names: one model can be routed through another provider id
    # (anthropic/claude-sonnet-5-5 runs on the claude-cli runtime).
    if trace.get("fallbackUsed") or (trace.get("winnerModel")
                                     and trace["winnerModel"] != model.split("/", 1)[-1]):
        raise ClientError("fallback", f"asked {model}, answered by {served or 'unknown'}")
    usage = (meta.get("agentMeta") or {}).get("usage") or {}
    text = meta.get("finalAssistantVisibleText")
    if text is None:
        text = "\n".join(p.get("text") or "" for p in result.get("payloads") or [])
    content, reasoning = strip_think(text or "")
    completion = meta.get("completion") or {}
    return {
        "content": content, "reasoning": reasoning,
        "finish_reason": completion.get("finishReason") or meta.get("stopReason"),
        "usage": {"prompt_tokens": usage.get("input", 0), "completion_tokens": usage.get("output", 0)},
        "served_model": served or None, "served_provider": trace.get("winnerProvider"),
        "cost": None, "latency_s": time.monotonic() - start,
    }
