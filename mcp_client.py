import os
import asyncio
import json
from typing import Optional, Dict, Any
from pathlib import Path
from langchain_mcp_adapters.client import MultiServerMCPClient
from httpx import BasicAuth
import base64

def load_mcp_config() -> Dict[str, Any]:
    """JSONファイルからMCP設定を読み込む"""
    config_path = Path(__file__).parent / "mcp_config.json"

    if not config_path.exists():
        print(f"Warning: MCP config file not found at {config_path}")
        return {}

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading MCP config: {e}")
        return {}


def get_mcp_client() -> Optional[MultiServerMCPClient]:
    """JSONファイルと環境変数からMCP設定を読み込み、MultiServerMCPClientを返す"""
    mcp_enabled = os.getenv("MCP_ENABLED", "false").lower() == "true"

    if not mcp_enabled:
        return None

    # JSONファイルから設定を読み込む
    config = load_mcp_config()
    if not config or "servers" not in config:
        print("Warning: MCP configuration not found in JSON file")
        return None

    try:
        # MultiServerMCPClientを初期化
        client = MultiServerMCPClient(connections=config["servers"])
        return client
    except Exception as e:
        print(f"Error initializing MCP client: {e}")
        return None


async def _get_mcp_tools_async():
    """MCPクライアントからツールを取得（非同期）"""
    client = get_mcp_client()
    if not client:
        return None

    try:
        # MultiServerMCPClientからツールを取得（非同期）
        tools = await client.get_tools()
        return tools if tools else None
    except Exception as e:
        print(f"Error getting MCP tools: {e}")
        return None


def get_mcp_tools():
    """MCPクライアントからツールを取得（同期ラッパー）"""
    try:
        return asyncio.run(_get_mcp_tools_async())
    except Exception as e:
        print(f"Error running async MCP tools: {e}")
        return None
