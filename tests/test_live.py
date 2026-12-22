"""Smoke test against a real iTop - skipped unless ITOP_* variables are set."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

pytestmark = pytest.mark.skipif(
    not all(os.getenv(v) for v in ("ITOP_BASE_URL", "ITOP_USER", "ITOP_PASSWORD")),
    reason="set ITOP_BASE_URL, ITOP_USER and ITOP_PASSWORD to run",
)


async def test_list_operations():
    import main

    assert "core/get" in await main.list_operations()


async def test_smart_query():
    import main

    out = await main.smart_query_v2_impl("how many organizations", limit=5)
    assert "❌" not in out
