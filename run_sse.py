#!/usr/bin/env python3
"""Run itop-mcp as SSE HTTP server for Open WebUI / remote MCP clients."""
import os

os.environ.setdefault("ITOP_BASE_URL", "http://itop.linksolution.com.ar/")
os.environ.setdefault("ITOP_USER", "supportbot")
os.environ.setdefault("ITOP_PASSWORD", "123Bot123!")
os.environ.setdefault("ITOP_VERSION", "1.4")

import mcp.server.fastmcp as _fmcp
_orig_init = _fmcp.FastMCP.__init__
def _patched_init(self, *args, **kwargs):
    kwargs.pop("description", None)  # FastMCP doesn't accept 'description' as kwarg
    kwargs.setdefault("host", "0.0.0.0")
    kwargs.setdefault("port", 8765)
    _orig_init(self, *args, **kwargs)
_fmcp.FastMCP.__init__ = _patched_init

import main  # noqa: E402

main.mcp.settings.host = "0.0.0.0"
main.mcp.settings.port = 8765
main.mcp.run(transport="streamable-http")
