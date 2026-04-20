"""MCP server registry — loads configs from config/mcp/ and .mcp.json."""

import json
import pathlib

CONFIG_DIR = pathlib.Path(__file__).parents[3] / "config" / "mcp"
MCP_JSON = pathlib.Path(__file__).parents[3] / ".mcp.json"


def load_servers() -> dict:
    servers: dict = {}

    # Load per-file configs from config/mcp/
    for cfg_file in sorted(CONFIG_DIR.glob("*.json")):
        data = json.loads(cfg_file.read_text(encoding="utf-8"))
        servers.update(data.get("mcpServers", {}))

    # Merge root .mcp.json (takes precedence)
    if MCP_JSON.exists():
        root = json.loads(MCP_JSON.read_text(encoding="utf-8"))
        servers.update(root.get("mcpServers", {}))

    return servers


def list_servers() -> None:
    servers = load_servers()
    if not servers:
        print("No MCP servers configured.")
        return
    print("Registered MCP servers:")
    for name, cfg in servers.items():
        cmd = cfg.get("command", "?")
        print(f"  {name}: {cmd}")
