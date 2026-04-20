"""Tests for the MCP server registry."""

import json
import pytest
from hermes.mcp import load_servers


def test_load_servers_empty(tmp_path, monkeypatch):
    monkeypatch.setattr("hermes.mcp.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("hermes.mcp.MCP_JSON", tmp_path / ".mcp.json")
    assert load_servers() == {}


def test_load_servers_from_mcp_json(tmp_path, monkeypatch):
    mcp_json = tmp_path / ".mcp.json"
    mcp_json.write_text(json.dumps({"mcpServers": {"my-server": {"command": "npx", "args": ["-y", "my-server"]}}}))
    monkeypatch.setattr("hermes.mcp.CONFIG_DIR", tmp_path / "mcp")
    (tmp_path / "mcp").mkdir()
    monkeypatch.setattr("hermes.mcp.MCP_JSON", mcp_json)

    servers = load_servers()
    assert "my-server" in servers
    assert servers["my-server"]["command"] == "npx"
