#!/usr/bin/env python3
"""Pluck MCP + x402 starter: a runnable Python demo against Pluck's live APIs.

Uses ONLY the free preview mirrors (``/api/v1/*``) and the public MCP server
(``https://plucklive.com/api/mcp``) -- no API key, no wallet, no payment.

The paid x402 v2 endpoints (``/api/x402/*``, Base USDC) are NOT called with
payment here. The script only performs a plain GET against one of them to show
the live HTTP 402 payment challenge, and stops there.

Run:
    python3 pluck_demo.py
    python3 pluck_demo.py --out sample-output.json

Requires Python 3.9+ and internet access. Standard library only.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "https://plucklive.com"
MCP_URL = BASE + "/api/mcp"
TIMEOUT = 20


def get_json(path):
    """GET a JSON endpoint, returning (status, parsed_json_or_error_dict)."""
    url = BASE + path
    req = urllib.request.Request(url, headers={"User-Agent": "pluck-mcp-starter/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read().decode("utf-8")
        except Exception:
            body = ""
        return exc.code, {"error": "HTTP %s" % exc.code, "body": body[:300]}
    except Exception as exc:  # network error etc.
        return 0, {"error": type(exc).__name__, "detail": str(exc)}


def post_json(url, payload):
    """POST JSON, tolerating both plain-JSON and SSE (text/event-stream) replies."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "pluck-mcp-starter/0.1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, parse_mcp_response(raw)
    except urllib.error.HTTPError as exc:
        return exc.code, {"error": "HTTP %s" % exc.code}
    except Exception as exc:
        return 0, {"error": type(exc).__name__, "detail": str(exc)}


def parse_mcp_response(raw):
    """Parse an MCP reply: plain JSON, or SSE lines starting with 'data:'."""
    raw = raw.strip()
    if raw.startswith("{"):
        return json.loads(raw)
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            payload = line[len("data:"):].strip()
            if payload.startswith("{"):
                return json.loads(payload)
    return {"error": "unparsed MCP response", "raw": raw[:300]}


def mcp_handshake():
    """MCP initialize + tools/list against the public Pluck MCP server."""
    status, init = post_json(
        MCP_URL,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "pluck-mcp-starter", "version": "0.1.0"},
            },
        },
    )
    result = {"initialize_http_status": status, "initialize": init}
    if status == 200 and isinstance(init, dict) and "result" in init:
        # Protocol handshake: notify initialized, then list tools.
        post_json(
            MCP_URL,
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
        )
        status2, tools = post_json(
            MCP_URL, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
        )
        result["tools_list_http_status"] = status2
        result["tools_list"] = tools
    return result


def x402_challenge():
    """Inspect a live x402 v2 payment challenge WITHOUT paying.

    A plain GET returns HTTP 402 with payment details. We record the status
    and the payment headers only -- no wallet, no signature, no USDC spent.
    """
    url = (
        BASE
        + "/api/x402/shopify-extract?url="
        + urllib.parse.quote("https://plucklive.com/for/skincare", safe="")
    )
    req = urllib.request.Request(url, headers={"User-Agent": "pluck-mcp-starter/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return {"http_status": resp.status, "note": "unexpected 200, no payment asked"}
    except urllib.error.HTTPError as exc:
        headers = {k.lower(): v for k, v in exc.headers.items()}
        return {
            "http_status": exc.code,
            "www_authenticate_present": "www-authenticate" in headers,
            "payment_required": exc.code == 402,
            "note": "402 = payment challenge only; this demo never pays it.",
        }
    except Exception as exc:
        return {"error": type(exc).__name__, "detail": str(exc)}


def main():
    parser = argparse.ArgumentParser(description="Pluck free-preview API demo")
    parser.add_argument("--out", default="sample-output.json")
    args = parser.parse_args()

    run = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "base": BASE,
        "note": (
            "All /api/v1/* calls below are Pluck's free preview mirrors. "
            "No key, no wallet, no payment was used."
        ),
    }

    steps = [
        ("url_markdown", "/api/v1/url-markdown?url=" + urllib.parse.quote("https://plucklive.com/agents", safe="")),
        ("github_repo", "/api/v1/github-repo?repo=" + urllib.parse.quote("octocat/Hello-World", safe="")),
        ("domain_intel", "/api/v1/domain-intel?domain=plucklive.com"),
        ("email_verify", "/api/v1/email-verify?email=" + urllib.parse.quote("hello@example.com", safe="")),
        ("seo_meta_audit", "/api/v1/seo-meta-audit?url=" + urllib.parse.quote("https://plucklive.com", safe="")),
        (
            "score_hook",
            "/api/v1/score-hook?hook="
            + urllib.parse.quote("Stop scrolling — this serum sold out twice", safe="")
            + "&product=" + urllib.parse.quote("vitamin C serum", safe=""),
        ),
    ]
    run["free_preview_calls"] = {}
    for name, path in steps:
        status, body = get_json(path)
        run["free_preview_calls"][name] = {"http_status": status, "response": body}
        print(f"[{name}] HTTP {status}")

    run["mcp_server"] = mcp_handshake()
    mcp_status = run["mcp_server"].get("initialize_http_status")
    print(f"[mcp initialize] HTTP {mcp_status}")
    tools = run["mcp_server"].get("tools_list", {})
    if isinstance(tools, dict) and "result" in tools:
        names = [t.get("name") for t in tools["result"].get("tools", [])]
        print(f"[mcp tools] {names}")

    run["x402_challenge_inspection"] = x402_challenge()
    print(f"[x402 challenge] HTTP {run['x402_challenge_inspection'].get('http_status')}")

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(run, fh, indent=2, ensure_ascii=False)
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
