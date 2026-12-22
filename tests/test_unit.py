"""Unit tests - no iTop instance needed."""
import asyncio
import json
import os
import sys

import httpx
import pytest

os.environ.setdefault("ITOP_BASE_URL", "https://itop.test")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


def make_client(handler):
    client = main.ITopClient("https://itop.test/", "user", "pass")
    client._http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return client


def test_tools_registered():
    names = {t.name for t in asyncio.run(main.mcp.list_tools())}
    assert names == {"smart_query_v2", "list_operations"}


def test_client_url_is_normalized():
    client = main.ITopClient("https://itop.test/", "u", "p")
    assert client.rest_url == "https://itop.test/webservices/rest.php"


async def test_make_request_posts_credentials_and_reuses_connection():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"code": 0, "message": "ok"})

    client = make_client(handler)
    http = client._http
    assert (await client.make_request({"operation": "list_operations"}))["code"] == 0
    await client.make_request({"operation": "list_operations"})
    assert client._http is http and len(seen) == 2
    body = seen[0].content.decode()
    assert "auth_user=user" in body and "list_operations" in body
    await client.aclose()
    assert client._http is None


async def test_http_error_is_truncated():
    client = make_client(lambda r: httpx.Response(500, text="x" * 5000))
    with pytest.raises(ValueError, match="HTTP error 500") as exc:
        await client.make_request({})
    assert len(str(exc.value)) < 300


async def test_connection_error():
    def boom(request):
        raise httpx.ConnectError("down")

    with pytest.raises(ConnectionError):
        await make_client(boom).make_request({})


def test_oql_quote_escapes_quotes_and_backslashes():
    assert main.oql_quote("O'Brien") == "O\\'Brien"
    assert main.oql_quote("a\\b") == "a\\\\b"


def test_oql_values_cannot_break_out_of_the_literal():
    evil = "x' OR 1=1 --"
    for f in (
        {"field": "name", "operator": "=", "value": evil},
        {"field": "name", "operator": "LIKE", "value": evil},
        {"field": "name", "operator": "IN", "values": [evil, "b"]},
    ):
        oql = main.SmartQueryBuilder.build_oql_query("Server", [f])
        assert "x\\' OR 1=1 --" in oql
        assert "x' OR" not in oql


@pytest.mark.parametrize(
    "query,expected",
    [
        ("show all production servers", "Server"),
        ("list virtual machines", "VirtualMachine"),
        ("count PCs by status", "PC"),
        ("tickets with SLA breach", "UserRequest"),
        ("show all tickets", "Ticket"),
        ("servers running slack", "Server"),
    ],
)
def test_class_detection(query, expected):
    assert main.smart_class_detection(query)[0] == expected


async def test_invalid_force_class_is_rejected_without_network(monkeypatch):
    monkeypatch.setattr(main, "get_itop_client", lambda: pytest.fail("no network"))
    out = await main.smart_query_v2_impl("x", force_class="Server WHERE 1=1")
    assert "Invalid class name" in out


async def test_generic_handler_end_to_end(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json={
                "code": 0,
                "message": "Found: 1",
                "objects": {"Rack::1": {"code": 0, "fields": {"name": "R1", "status": "ok"}}},
            },
        )

    client = make_client(handler)
    monkeypatch.setattr(main, "get_itop_client", lambda: client)
    out = await main.smart_query_v2_impl("list racks", force_class="Rack")
    assert "R1" in out and "Rack" in out
    assert client._http is None  # closed after the query


def test_main_exits_without_credentials(monkeypatch, capsys):
    monkeypatch.setattr(main, "ITOP_USER", "")
    with pytest.raises(SystemExit):
        main.main()
    captured = capsys.readouterr()
    assert captured.out == "" and "ITOP_BASE_URL" in captured.err
