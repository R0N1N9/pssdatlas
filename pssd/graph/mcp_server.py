"""A small MCP server (JSON-RPC 2.0 over stdio) so an AI assistant can quote the graph.

Run with `python -m pssd.graph mcp`. It is read-only and needs no network.
"""

from __future__ import annotations

import json
import sys

from . import __version__
from .graph import load_graph
from .query import DISCLAIMER, describe, search, statements_for

TOOLS = [
    {"name": "find", "description": "Find drugs, symptoms, hormones or receptors in the PSSD evidence graph by name.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "evidence", "description": "Exact quoted sentences about one thing, or linking two things. Use ids from `find`.",
     "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}, "other_id": {"type": "string"}},
                     "required": ["id"]}},
    {"name": "summary", "description": "Plain-text summary of everything the graph holds about one thing.",
     "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}},
    {"name": "disagreements", "description": "Pairs of sentences where sources do not agree.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def call(graph: dict, name: str, args: dict):
    ids = {n["id"] for n in graph["nodes"]}
    if name == "find":
        return [{"id": n["id"], "label": n["label"], "type": n["type"]} for n in search(graph, args["text"])[:15]]
    if name in ("evidence", "summary") and args.get("id") not in ids:
        raise ValueError(f"Unknown id {args.get('id')!r}. Call `find` first.")
    if name == "evidence":
        return {"note": DISCLAIMER, "statements": statements_for(graph, args["id"], args.get("other_id"))}
    if name == "summary":
        return describe(graph, args["id"], limit=20)
    if name == "disagreements":
        by_id = {s["id"]: s for s in graph["statements"]}
        return {"note": DISCLAIMER, "pairs": [{"a": by_id[c["a"]], "b": by_id[c["b"]]} for c in graph["conflicts"]]}
    raise ValueError(f"Unknown tool {name!r}")


def handle(graph: dict, msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:
        return None  # notification
    try:
        if method == "initialize":
            result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                      "serverInfo": {"name": "genesislab", "version": __version__}}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = msg.get("params", {})
            out = call(graph, params.get("name"), params.get("arguments") or {})
            text = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False, indent=1)
            result = {"content": [{"type": "text", "text": text}]}
        elif method == "ping":
            result = {}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown method {method}"}}
    except Exception as exc:  # report tool errors to the client instead of crashing the server
        return {"jsonrpc": "2.0", "id": mid,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def serve() -> None:
    graph = load_graph()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            reply = handle(graph, json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()
