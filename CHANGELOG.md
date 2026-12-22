# Changelog

All notable changes to the iTop MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.1] - 2026-12-23

### Fixed
- **Server failed to start**: `FastMCP(description=...)` is not a valid argument, so startup crashed with a `TypeError`, and an unpinned `mcp` now resolves to 2.x, which renamed `FastMCP`. The server is ported to `MCPServer` (`mcp>=2.4,<3`).
- **OQL injection / broken queries**: values with a quote (for example `O'Brien`) are now escaped, and `force_class` must be a valid class name.
- **SLA routing**: queries such as "tickets with SLA breach" went to the generic `Ticket` handler, which has no SLA logic. They now reach `UserRequest`. Matching is word-based, so "slack" no longer counts as "SLA".
- Startup errors go to stderr, so they no longer corrupt the stdio protocol stream.
- Node.js port works again: it could not run at all as built (ESM output but a CommonJS entry guard), its Jest and ESLint setups were broken, and dotenv 17+ would have printed to the stdio stream. It now builds, lints and passes its tests.

### Added
- `MCP_TRANSPORT=streamable-http` (with `MCP_HOST` / `MCP_PORT`) to serve over HTTP; binds to `127.0.0.1` by default.
- Real unit tests (HTTP client, OQL escaping, class detection, end to end) and a GitHub Actions workflow.

### Changed
- **Python 3.11 or newer is required** (the `mcp` 2.x SDK needs it). Dependencies updated: `mcp` 2.4, pytest 9, pytest-asyncio 1. Node.js port: MCP SDK 0.5 → 1.x, TypeScript 6, Jest 30, ESLint 10 (flat config), dotenv 18, `@types/node` 24 (needs Node 20.19+). TypeScript 7 is not used yet because `ts-jest` does not support it.
- The HTTP connection is reused within a query, error bodies are truncated, and `limit` is capped at 500.
- The wheel now contains only `main.py` (it used to bundle the whole repository).
- Project links point to `cdmx-in/itop-mcp`.

### Removed
- Stale status documents, empty and obsolete scripts, a duplicate `Makefile.new`, and `USAGE.md` (it described tools that no longer exist).

## [1.2.0] - 2025-07-16

### Added
- **Smart Query Processor V2**: Complete rewrite with class-specific handlers for enhanced natural language query processing
- **Specialized Class Handlers**: Dedicated handlers for 12+ iTop classes including:
  - **Ticket Management**: UserRequest, Ticket, Change, Incident, Problem
  - **Infrastructure**: Server, PC, VirtualMachine, NetworkDevice  
  - **People & Organization**: Person, Team, Organization
- **Advanced Query Features**:
  - Automatic class detection from natural language queries
  - Real-time schema discovery using `*+` output fields
  - Intelligent field mapping with user-friendly aliases
  - Enhanced filtering with regex pattern matching
  - Sophisticated grouping and breakdown capabilities
  - SLA compliance analysis and deadline tracking
  - Multi-server name detection with fuzzy matching
- **Enhanced Result Formatting**:
  - Class-specific output formatting with relevant icons
  - Detailed vs summary view modes
  - Grouped results with statistical breakdowns
  - Software-focused results for infrastructure queries
  - Improved error handling with actionable suggestions
- **Generic Handler Framework**: Fallback support for classes without specific handlers
- **Extensible Architecture**: Easy addition of new class handlers following the base pattern

### Enhanced
- **Query Intelligence**: Improved natural language understanding for complex ITSM scenarios
- **Field Mappings**: Comprehensive field mappings for each supported class
- **Error Handling**: Better error messages with troubleshooting guidance
- **Performance**: Optimized queries with targeted field selection

### Technical Improvements
- **Code Organization**: Modular handler-based architecture for better maintainability
- **Type Safety**: Enhanced type annotations and validation
- **Documentation**: Inline documentation for all handler classes and methods

## [1.1.0] - 2025-07-10

### Added
- Smart Query Processor: Accepts natural language ITSM queries and maps them to iTop classes and fields automatically.
- Dynamic Schema Discovery: Automatically detects available iTop classes and their fields for flexible, schema-aware queries.
- Advanced Query Features: Supports grouping, filtering, SLA-based stats, and relationship navigation in natural language queries.
- Enhanced User-Facing Features: Added support for queries such as PC/Server/VM counts, status breakdowns, SLA compliance, and more.
- Extensibility: Framework for adding new query types and custom logic with minimal code changes.
- Improved Documentation: Comprehensive rewrite of README.md, including advanced usage, extensibility, and feature documentation.

### Changed
- README.md updated for clarity, completeness, and alignment with new features and usage patterns.

### Fixed
- Minor documentation and usage guide corrections.

## [1.0.0] - 2025-06-15

### Added
- Initial release of iTop MCP Server
- Complete Model Context Protocol server for iTop ITSM integration
- 8 comprehensive tools for iTop REST API operations:
  - `list_operations`: List available API operations
  - `get_objects`: Search and retrieve iTop objects  
  - `create_object`: Create new tickets/CIs/users
  - `update_object`: Update existing objects
  - `delete_object`: Safe deletion with simulation mode
  - `apply_stimulus`: Apply state transitions
  - `get_related_objects`: Find dependencies/impacts
  - `check_credentials`: Validate API access
- Full CRUD support (create, read, update, delete)
- State management with stimulus application
- Relationship discovery and impact analysis
- Comprehensive error handling and validation
- Safety features (simulation mode for deletions)
- Complete documentation (README, USAGE guide, PUBLISHING guide)
- Development tools (Makefile, test scripts)
- Configuration templates
- Claude Desktop integration examples
- MIT License
- PyPI publishing configuration
- Production-ready error handling

### Technical Features
- FastMCP framework for MCP protocol
- httpx for async HTTP requests
- Comprehensive type hints and documentation
- Environment-based configuration
- Python 3.10+ support

### Documentation
- Comprehensive README with installation and usage
- Detailed USAGE guide with examples
- Publishing guide for maintainers
- Project summary and architecture overview
- Configuration templates for easy setup

[1.0.0]: https://github.com/roneydsilva/itop-mcp/releases/tag/v1.0.0
