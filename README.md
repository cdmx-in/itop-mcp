<div align="center">

# 🎫 iTop MCP Server

**Ask your AI assistant about iTop in plain English.**
Tickets, servers, VMs, people and SLAs, without writing a single OQL query.

[![PyPI](https://img.shields.io/pypi/v/itop-mcp?color=3775A9&logo=pypi&logoColor=white&label=PyPI)](https://pypi.org/project/itop-mcp/)
[![Python](https://img.shields.io/pypi/pyversions/itop-mcp?color=3776AB&logo=python&logoColor=white)](https://pypi.org/project/itop-mcp/)
[![CI](https://img.shields.io/github/actions/workflow/status/cdmx-in/itop-mcp/ci.yml?branch=main&label=tests&logo=github)](https://github.com/cdmx-in/itop-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-server-8A2BE2)](https://modelcontextprotocol.io/)
[![Access](https://img.shields.io/badge/iTop%20access-read--only-orange)](#-security)

[Quick start](#-quick-start) · [Connect a client](#-connect-your-ai-client) · [What you can ask](#-what-you-can-ask) · [Configuration](#%EF%B8%8F-configuration) · [Security](#-security) · [cdmx.in](https://cdmx.in)

</div>

---

## ✨ What it does

A [Model Context Protocol](https://modelcontextprotocol.io/) server for [iTop](https://www.combodo.com/itop) ITSM. Your assistant (Claude Desktop, Claude Code, Open WebUI, …) asks a question; the server works out which iTop class you mean, builds the query, and returns a readable answer.

| 🧰 Tool | What it does |
|---|---|
| `smart_query_v2` | Natural-language query. Detects the class, filters, groups, counts and compares. |
| `list_operations` | Lists the REST operations your iTop exposes (handy as a connection check). |

- 🧠 **Automatic class detection**: `"critical servers"` → `Server`, `"open user requests"` → `UserRequest`
- 🧩 **12 specialised handlers**: UserRequest, Ticket, Change, Incident, Problem, Server, PC, VirtualMachine, NetworkDevice, Person, Team, Organization. Any other class works through a generic handler.
- ⏱️ **SLA and deadline analysis**: breached, on time, closed vs. not closed on time
- 📊 **Grouping and counts**: *by organization, status, location…*
- 🔎 **Fuzzy name matching** for servers, people and teams
- 🔒 **Read-only**: the server only ever reads from iTop

## 🚀 Quick start

**1. Prepare iTop.** Create a user with the **REST Services User** profile (and read rights on what you want to query).

**2. Install** (pick one):

```bash
uvx itop-mcp          # run without installing (needs uv)
pip install itop-mcp  # or install with pip
```

**3. Set your connection:**

```bash
export ITOP_BASE_URL="https://your-itop-instance.com"
export ITOP_USER="your-username"
export ITOP_PASSWORD="your-password"
```

**4. Run it:** `itop-mcp` (talks MCP over stdio). Normally your AI client starts it for you, see below.

## 🔌 Connect your AI client

Add this to your client's MCP config (Claude Desktop: `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "itop": {
      "command": "uvx",
      "args": ["itop-mcp"],
      "env": {
        "ITOP_BASE_URL": "https://your-itop-instance.com",
        "ITOP_USER": "your-username",
        "ITOP_PASSWORD": "your-password"
      }
    }
  }
}
```

Claude Code: `claude mcp add itop -e ITOP_BASE_URL=... -e ITOP_USER=... -e ITOP_PASSWORD=... -- uvx itop-mcp`

<details>
<summary>🐙 From source / 🌐 over HTTP (Open WebUI and other remote clients)</summary>

**From source**

```bash
git clone https://github.com/cdmx-in/itop-mcp.git && cd itop-mcp
cp .env.example .env   # fill in your details
set -a; source .env; set +a   # the server reads real environment variables, not .env itself
uv run itop-mcp
```

**Streamable HTTP**

```bash
MCP_TRANSPORT=streamable-http MCP_PORT=8765 itop-mcp   # serves http://127.0.0.1:8765/mcp
```

The server has **no authentication of its own** and binds to `127.0.0.1` by default. Set `MCP_HOST` only behind a reverse proxy that authenticates callers.

To run it as a service, see the example unit [`itop-mcp.service`](itop-mcp.service).

</details>

## 💬 What you can ask

| 🏷️ Area | Examples |
|---|---|
| 🎫 Tickets | *"Show high priority user requests"* · *"Incidents created this week"* · *"Tickets with SLA breaches"* |
| ⏱️ SLA | *"Tickets closed vs not closed on time based on SLA"* · *"Change requests completed vs not completed on time"* |
| 🖥️ Infrastructure | *"List production servers"* · *"Count PCs by status"* · *"Critical VMs by organization"* · *"Show software on Server2"* |
| 🌐 Network | *"Network switches in Datacenter A"* · *"Network devices and their location"* |
| 👥 People | *"Active people in the IT department"* · *"Teams by organization"* |

Not sure which class a question maps to? Pass `force_class` (for example `Rack`) to `smart_query_v2` to override detection.

## ⚙️ Configuration

| Variable | Required | Default | Purpose |
|---|:---:|---|---|
| `ITOP_BASE_URL` | ✅ | | iTop URL, no trailing slash |
| `ITOP_USER` | ✅ | | iTop user with the *REST Services User* profile |
| `ITOP_PASSWORD` | ✅ | | Its password |
| `ITOP_VERSION` | | `1.4` | iTop REST API version |
| `MCP_TRANSPORT` | | `stdio` | `stdio` or `streamable-http` |
| `MCP_HOST` / `MCP_PORT` | | `127.0.0.1` / `8765` | HTTP transport only |

## 🔒 Security

- **Read-only**: only `core/get` and `list_operations` are ever sent to iTop.
- Use a **dedicated iTop account with minimal rights**; the assistant can see whatever that account can see.
- Query values are escaped before they reach OQL, and `force_class` is validated.
- Always use **HTTPS** for your iTop URL; credentials travel with every request.

## 🛠️ Development

```bash
pip install -e ".[dev]"
pytest                       # unit tests, no iTop needed
ITOP_BASE_URL=... ITOP_USER=... ITOP_PASSWORD=... pytest tests/test_live.py   # optional smoke test
```

Everything lives in [`main.py`](main.py). To support a new class, subclass `SmartHandlerBase` and register it in `smart_query_v2_impl`. PRs welcome 🙌

> 📦 [`nodejs/`](nodejs) is a separate TypeScript port with its own, older tool set (`get_objects`, `get_support_tickets`, …). It builds, lints and passes its tests in CI, but it is not kept in step with the Python server.

## 📄 License

[MIT](LICENSE) © [Roney Dsilva](https://cdmx.in) · Built by [CDMX](https://cdmx.in) 💙
