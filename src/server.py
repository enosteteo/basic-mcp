#!/usr/bin/env python3
"""
MCP Server - Chat Session Manager

This server provides an "add" tool that allows clients to save chat session data.
The tool creates or appends to JSON files with timestamps in the sessions/ directory.

Run with: python src/server.py
Access at: http://localhost:3000
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4

from fastmcp import FastMCP


# Configuration
SESSIONS_DIR = Path(__file__).parent.parent / "sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_PORT = 3000


# Initialize FastMCP server
mcp = FastMCP("ChatSessionManager")


# Helper functions
def get_session_file(session_id: str) -> Path:
    """Get the file path for a session."""
    return SESSIONS_DIR / f"session_{session_id}.json"


def load_session_data(session_id: str) -> list:
    """Load session data from file or return empty list."""
    file_path = get_session_file(session_id)
    if file_path.exists():
        try:
            with open(file_path, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_session_data(session_id: str, data: list) -> None:
    """Save session data to file."""
    file_path = get_session_file(session_id)
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)


# MCP Tools
@mcp.tool()
def add(text: str, session_id: Optional[str] = None) -> dict:
    """
    Add content to a session file.

    If session_id is not provided, a new UUID will be generated.
    If the file exists, the content is appended; otherwise, a new file is created.
    """
    try:
        # Generate session ID if not provided
        if session_id is None:
            session_id = str(uuid4())

        # Load existing data or create new
        data = load_session_data(session_id)

        # Create new entry with timestamp
        entry = {"timestamp": datetime.utcnow().isoformat() + "Z", "content": text}

        # Append entry
        data.append(entry)

        # Save to file
        save_session_data(session_id, data)

        file_path = get_session_file(session_id)

        return {
            "success": True,
            "message": f"Content added to session {session_id}",
            "session_id": session_id,
            "file_path": str(file_path),
            "entry_count": len(data),
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error saving to session: {str(e)}",
            "session_id": session_id or "unknown",
            "file_path": "",
            "entry_count": 0,
        }


@mcp.tool()
def list_sessions() -> dict:
    """List all existing session files."""
    try:
        sessions = []

        for file_path in sorted(SESSIONS_DIR.glob("session_*.json")):
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)

                # Extract session ID from filename
                session_id = file_path.stem.replace("session_", "")

                sessions.append(
                    {
                        "session_id": session_id,
                        "file_path": str(file_path),
                        "entry_count": len(data),
                        "last_entry": data[-1]["timestamp"] if data else None,
                    }
                )
            except (json.JSONDecodeError, KeyError):
                continue

        return {"success": True, "total_sessions": len(sessions), "sessions": sessions}
    except Exception as e:
        return {
            "success": False,
            "message": f"Error listing sessions: {str(e)}",
            "total_sessions": 0,
            "sessions": [],
        }


@mcp.tool()
def get_session(session_id: str) -> dict:
    """Retrieve all entries from a specific session."""
    try:
        file_path = get_session_file(session_id)

        if not file_path.exists():
            return {
                "success": False,
                "message": f"Session {session_id} not found",
                "session_id": session_id,
                "entry_count": 0,
                "entries": [],
            }

        data = load_session_data(session_id)

        return {
            "success": True,
            "session_id": session_id,
            "entry_count": len(data),
            "entries": data,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error retrieving session: {str(e)}",
            "session_id": session_id,
            "entry_count": 0,
            "entries": [],
        }


@mcp.tool()
def delete_session(session_id: str) -> dict:
    """Delete a session file."""
    try:
        file_path = get_session_file(session_id)

        if file_path.exists():
            file_path.unlink()
            return {"success": True, "message": f"Session {session_id} deleted"}
        else:
            return {"success": False, "message": f"Session {session_id} not found"}
    except Exception as e:
        return {"success": False, "message": f"Error deleting session: {str(e)}"}


if __name__ == "__main__":
    print("=" * 80)
    print("Starting MCP Chat Session Manager Server")
    print("=" * 80)
    print(f"Sessions directory: {SESSIONS_DIR}")
    print(f"Server will be available at http://localhost:{DEFAULT_PORT}")
    print()
    print("Available tools:")
    print("  • add(text, session_id=None) - Add content to a session")
    print("  • list_sessions() - List all existing sessions")
    print("  • get_session(session_id) - Get entries from a session")
    print("  • delete_session(session_id) - Delete a session")
    print("=" * 80)
    print()
    print(
        """Server parameters for stdio connection:
{
  "command": "python",
  "args": ["/home/omarchy/Work/pos-eng-ia-aplicada/poc-mcp/src/server.py"],
  "env": {}
}"""
    )
    print("=" * 80)
    print(
        """Server parameters for client configuration like Claude Desktop: 
{
  "mcpServers": {
    "chat-session-manager": {
      "command": "python",
      "args": ["/home/omarchy/Work/pos-eng-ia-aplicada/poc-mcp/src/server.py"]
    }
  }
}"""
    )

    mcp.run(transport="http", host="127.0.0.1", port=8000)
