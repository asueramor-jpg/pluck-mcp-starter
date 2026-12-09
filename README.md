# Pluck MCP + x402 Starter

A clean, runnable starter kit for [Pluck](https://plucklive.com) — interactive
9:16 AI live-shopping hosts for Shopify & TikTok Shop sellers — built around
Pluck's official MCP server and its pay-per-call x402 APIs.

Built as an open-source example for a Pluck Taskmarket bounty.

## What this is

- A **Python demo** (`pluck_demo.py`, standard library only) that calls Pluck's
  live **free preview mirrors** (`/api/v1/*`): URL-to-Markdown, GitHub repo
  lookup, domain intel, email verify, SEO/GEO audit, and the TikTok hook
  scorer — no API key, no wallet, no payment.
- A **live MCP handshake** against the official Pluck MCP server
  (`com.plucklive/pluck` at `https://plucklive.com/api/mcp`).
- A **read-only inspection** of a live x402 v2 payment challenge (HTTP 402) —
  the demo never pays it. Paying a call needs a Base USDC wallet and is
  deliberately out of scope here.

## Quick start

```bash
python3 pluck_demo.py
python3 pluck_demo.py --out sample-output.json
```

Requires Python 3.9+ and internet access. No dependencies to install.

## Use Pluck MCP in Claude Code / Cursor

One-line install in Claude Code:

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

Or paste this into Claude Desktop / Cursor / Codex config (see
`mcp-config.json`):

```json
{
  "mcpServers": {
    "pluck": {
      "url": "https://plucklive.com/api/mcp"
    }
  }
}
```

## Paid x402 endpoints (for reference — not used by the demo)

Pluck exposes 16 pay-per-call endpoints under `/api/x402/*` (Base USDC,
$0.002–$0.05/call), e.g. `url-markdown`, `shopify-extract`, `score-hook`,
`product-pack`. A plain request returns HTTP 402 with the payment terms; see
the `x402_challenge_inspection` section of `sample-output.json`.
Full list: https://plucklive.com/agents

## Honest notes

- The free `/api/v1/*` mirrors return the same shapes as the paid endpoints
  for the calls covered here, but they are previews — rate limits and
  availability can change, and not every paid endpoint has a free mirror.
- The MCP server handshake and `tools/list` work without payment in this
  demo; individual paid tools behind it still require an x402 payment.
- Sample output in `sample-output.json` was captured live on 2026-12-09 by running
  `python3 pluck_demo.py`. Re-run it any time to get fresh output.

## Links

- Pluck: https://plucklive.com
- Agents & x402 hub: https://plucklive.com/agents
- MCP registry entry: `com.plucklive/pluck`

## License

MIT — see [LICENSE](LICENSE).
