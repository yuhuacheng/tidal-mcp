# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TIDAL MCP is a Model Context Protocol server that provides an AI assistant with access to TIDAL music streaming services. It enables personalized music recommendations, playlist management, and integration with user's TIDAL account through a dual-architecture system.

## Architecture

The project uses a dual-server architecture:

- **MCP Server** (`mcp_server/server.py`): FastMCP-based server that exposes TIDAL tools to AI clients
- **Flask API Server** (`tidal_api/app.py`): REST API backend that handles TIDAL authentication and API interactions
- **Browser Session Handler** (`tidal_api/browser_session.py`): Custom TIDAL authentication using browser-based OAuth

The MCP server communicates with the Flask API via HTTP requests on a configurable port (default: 5050).

## Development Commands

### Installation and Setup
```bash
# Install dependencies with uv (recommended)
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install --editable .

# Alternative: Install system-wide
uv pip install -e .
```

### Running the Services

#### MCP Server (primary interface)
```bash
# Run with MCP inspector for testing
npx @modelcontextprotocol/inspector uv --directory /path/to/tidal-mcp run python mcp_server/server.py

# Direct execution
uv run python mcp_server/server.py
```

#### Flask API Server (standalone testing)
```bash
# Set custom port if needed
export TIDAL_MCP_PORT=5100
uv run python tidal_api/app.py
```

### Development Testing
```bash
# Test MCP server functionality
mcp run mcp_server/server.py

# Test Flask API endpoints directly
curl http://localhost:5050/api/auth/status
```

## Key Components

### MCP Tools Available
- `tidal_login`: Browser-based TIDAL authentication 
- `get_favorite_tracks`: Retrieve user's favorite tracks
- `recommend_tracks`: Get personalized recommendations with filtering
- `create_tidal_playlist`: Create playlists with specified tracks
- `get_user_playlists`: List all user playlists
- `get_playlist_tracks`: Get tracks from specific playlist
- `delete_tidal_playlist`: Remove playlists from account

### Authentication Flow
1. MCP server starts Flask API subprocess automatically
2. User calls `tidal_login` tool which opens browser for OAuth
3. Session token stored in temp directory (`tidal-session-oauth.json`)
4. Subsequent API calls authenticate using stored session

### Configuration
- **Port**: Set via `TIDAL_MCP_PORT` environment variable (default: 5050)
- **Session Storage**: Uses system temp directory for OAuth tokens
- **MCP Client**: Configured in Claude Desktop with uv command execution

## Dependencies

Core dependencies from `pyproject.toml`:
- `flask>=3.1.0` - REST API server
- `mcp[cli]>=1.6.0` - Model Context Protocol framework
- `requests>=2.32.3` - HTTP client for API calls
- `tidalapi>=0.8.3` - TIDAL API wrapper

## Important Notes

- Requires active TIDAL subscription for full functionality
- Authentication uses browser-based OAuth flow via temporary local server
- MCP server automatically manages Flask subprocess lifecycle
- Session tokens are automatically refreshed through tidalapi library
- Concurrent track recommendation processing for performance
- Built-in duplicate removal and filtering capabilities

## Troubleshooting

### Port Conflicts
If default port 5050 is in use, set environment variable:
```bash
export TIDAL_MCP_PORT=5100
```

### Authentication Issues
- Ensure TIDAL session file exists in temp directory
- Check browser popup blockers during OAuth flow
- Verify TIDAL account has active subscription

### MCP Integration
Configure in Claude Desktop with absolute paths to uv executable and project directory.