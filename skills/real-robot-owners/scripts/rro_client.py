#!/usr/bin/env python3
"""
Zero-dependency client for the RealRobotOwners MCP server (https://realrobotowners.com/mcp).
Use it when the MCP server is not connected to your assistant. Python 3.9+, standard library only.

  python3 rro_client.py search "Litter-Robot 4"
  python3 rro_client.py summary litter-robot-4
  python3 rro_client.py submit --company whisker --robot litter-robot-4 --rating 4 \
      --owned "1 to 2 years" --still-using works --would-buy-again Yes \
      --email owner@example.com --source-agent Claude --review "Owner's own words"
  python3 rro_client.py request-listing --company "Brand" --model "Model" --url https://example.com/robot

Only run `submit` after the owner has seen the exact draft and said yes.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

MCP_URL = "https://realrobotowners.com/mcp"
OWNED = ["Under 1 month", "1 to 3 months", "3 to 6 months", "6 to 12 months", "1 to 2 years", "Over 2 years"]
STILL = ["works", "problems", "stopped", "returned"]


def mcp_call(tool: str, arguments: dict) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments}}
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "real-robot-owners-skill/1.0.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')[:400]}")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach {MCP_URL}: {e.reason}")
    # Streamable HTTP may answer as an event stream; take the first data line.
    if raw.lstrip().startswith("event:") or raw.lstrip().startswith("data:"):
        raw = next((line[5:].strip() for line in raw.splitlines() if line.startswith("data:")), "{}")
    data = json.loads(raw)
    if "error" in data:
        sys.exit(f"Error: {json.dumps(data['error'])}")
    result = data.get("result", {})
    if "structuredContent" in result:
        return result["structuredContent"]
    for item in result.get("content", []):
        if item.get("type") == "text":
            try:
                return json.loads(item["text"])
            except json.JSONDecodeError:
                return {"text": item["text"]}
    return result


def main() -> None:
    p = argparse.ArgumentParser(description="RealRobotOwners client (no MCP setup needed)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="find a robot's company and model slugs")
    s.add_argument("query", nargs="?", default="")
    s.add_argument("--category", default="")

    m = sub.add_parser("summary", help="what AI tells buyers vs. what real owners say")
    m.add_argument("robot")

    r = sub.add_parser("submit", help="submit an owner-approved review")
    r.add_argument("--company", required=True)
    r.add_argument("--robot", required=True)
    r.add_argument("--rating", required=True, type=int, choices=range(1, 6))
    r.add_argument("--owned", required=True, choices=OWNED)
    r.add_argument("--still-using", choices=STILL)
    r.add_argument("--would-buy-again", required=True, choices=["Yes", "Maybe", "No"])
    r.add_argument("--email", required=True)
    r.add_argument("--review", required=True)
    r.add_argument("--title", default="")
    r.add_argument("--source-agent", default="")

    lst = sub.add_parser("request-listing", help="ask for an unlisted commercial robot to be added")
    lst.add_argument("--company", required=True)
    lst.add_argument("--model", required=True)
    lst.add_argument("--url", required=True)
    lst.add_argument("--email", default="")

    a = p.parse_args()
    if a.cmd == "search":
        args = {"query": a.query}
        if a.category:
            args["category"] = a.category
        out = mcp_call("search_robots", args)
    elif a.cmd == "summary":
        out = mcp_call("get_robot_summary", {"robot": a.robot})
    elif a.cmd == "submit":
        args = {
            "company": a.company, "robot": a.robot, "rating": a.rating, "owned": a.owned,
            "would_buy_again": a.would_buy_again, "email": a.email, "review": a.review,
        }
        if a.still_using:
            args["still_using"] = a.still_using
        if a.title:
            args["title"] = a.title
        if a.source_agent:
            args["source_agent"] = a.source_agent
        out = mcp_call("submit_owner_review", args)
    else:
        args = {"company": a.company, "model": a.model, "product_url": a.url}
        if a.email:
            args["email"] = a.email
        out = mcp_call("request_robot_listing", args)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
