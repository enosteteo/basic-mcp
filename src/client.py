#!/usr/bin/env python3
"""
MCP Client - Chat Session Manager

This client connects to the MCP Chat Session Manager server and allows users
to save data to sessions with confirmation.

Run with: python src/client.py
Requires: MCP server running at http://localhost:3000
"""

import asyncio
import json
import sys

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    """Main client loop."""

    SERVER_URL = "http://localhost:8000/mcp"
    SESSION_ID = None

    print("\n" + "=" * 80)
    print("MCP Chat Session Manager - Client")
    print("=" * 80)
    print(f"Connecting to server at {SERVER_URL}...")

    try:
        # Connect to a streamable HTTP server
        async with streamable_http_client(SERVER_URL) as (
            read_stream,
            write_stream,
            _,
        ):
            async with ClientSession(read_stream, write_stream) as session:
                # Initialize connection
                await session.initialize()
                print("✓ Connected successfully!\n")

                # Get available tools
                tools = await session.list_tools()
                tool_names = [tool.name for tool in tools.tools]
                print(f"✓ Available tools: {', '.join(tool_names)}")
                print()
                print(
                    "Commands: <text>, session, list, load <id>, view, delete <id>, quit\n"
                )

                while True:
                    try:
                        user_input = input("> Enter data (or command): ").strip()

                        if not user_input:
                            continue

                        # Handle commands
                        if user_input.lower() == "quit":
                            print("Goodbye!")
                            break

                        elif user_input.lower() == "session":
                            status = (
                                SESSION_ID
                                if SESSION_ID
                                else "Not set (will auto-generate on first save)"
                            )
                            print(f"Current session ID: {status}\n")
                            continue

                        elif user_input.lower() == "list":
                            print("Fetching sessions...\n")
                            result = await session.call_tool("list_sessions", {})
                            response = json.loads(result.content[0].text)

                            total = response.get("total_sessions", 0)
                            sessions = response.get("sessions", [])

                            print(f"Total sessions: {total}\n")
                            if total > 0:
                                print("Sessions:")
                                for sess in sessions:
                                    sid = sess.get("session_id", "?")
                                    count = sess.get("entry_count", 0)
                                    last = sess.get("last_entry", "N/A")
                                    print(f"  - {sid}: {count} entries")
                                    print(f"    Last: {last}")
                            else:
                                print("No sessions found.")
                            print()
                            continue

                        elif user_input.lower() == "view":
                            if not SESSION_ID:
                                print(
                                    "✗ No session loaded. Use 'load <session_id>' first.\n"
                                )
                                continue

                            print(f"Fetching session {SESSION_ID}...\n")
                            result = await session.call_tool(
                                "get_session", {"session_id": SESSION_ID}
                            )
                            response = json.loads(result.content[0].text)

                            if response.get("success"):
                                entry_count = response.get("entry_count", 0)
                                entries = response.get("entries", [])

                                print(f"Session: {SESSION_ID}")
                                print(f"Total entries: {entry_count}\n")

                                if entry_count > 0:
                                    print("Content:\n")
                                    for idx, entry in enumerate(entries, 1):
                                        ts = entry.get("timestamp", "?")
                                        content = entry.get("content", "")
                                        print(f"  [{idx}] {ts}")
                                        print(f"      {content}\n")
                                else:
                                    print("(empty)")
                            else:
                                print(
                                    f"✗ {response.get('message', 'Error retrieving session')}\n"
                                )
                            continue

                        elif user_input.lower().startswith("load "):
                            new_session_id = user_input[5:].strip()
                            print(f"Loading session {new_session_id}...\n")

                            result = await session.call_tool(
                                "get_session", {"session_id": new_session_id}
                            )

                            response = json.loads(result.content[0].text)

                            if response.get("success"):
                                SESSION_ID = new_session_id
                                entry_count = response.get("entry_count", 0)
                                print(f"✓ Session ID set to: {SESSION_ID}")
                                print(f"✓ Loaded session with {entry_count} entries\n")
                            else:
                                print(
                                    f"✗ {response.get('message', 'Error loading session')}\n"
                                )
                            continue

                        elif user_input.lower().startswith("delete "):
                            delete_id = user_input[7:].strip()
                            confirm = (
                                input(f"Delete session {delete_id}? (yes/no): ")
                                .strip()
                                .lower()
                            )

                            if confirm in ["yes", "y"]:
                                result = await session.call_tool(
                                    "delete_session", {"session_id": delete_id}
                                )
                                response = json.loads(result.content[0].text)

                                if response.get("success"):
                                    print(
                                        f"✓ {response.get('message', 'Session deleted')}\n"
                                    )
                                    if SESSION_ID == delete_id:
                                        SESSION_ID = None
                                else:
                                    print(
                                        f"✗ {response.get('message', 'Error deleting session')}\n"
                                    )
                            else:
                                print("Delete cancelled.\n")
                            continue

                        # Handle data saving
                        print(f"\n{'=' * 80}")
                        print("Data to save:")
                        print("=" * 80)
                        print(user_input)
                        print("=" * 80)

                        if SESSION_ID:
                            print(f"Session ID: {SESSION_ID}")
                        else:
                            print("Session ID: Will auto-generate new ID")

                        # Confirmation prompt
                        confirm = input("\nConfirm save? (yes/no): ").strip().lower()

                        if confirm in ["yes", "y"]:
                            print("Saving...\n")

                            # Prepare parameters
                            params = {"text": user_input}
                            if SESSION_ID:
                                params["session_id"] = SESSION_ID

                            # Call add tool
                            result = await session.call_tool("add", params)

                            response = json.loads(result.content[0].text)

                            if response.get("success"):
                                SESSION_ID = response.get("session_id")
                                entry_count = response.get("entry_count", 0)
                                file_path = response.get("file_path", "")

                                print("✓ Success!")
                                print(f"  Session ID: {SESSION_ID}")
                                print(f"  File: {file_path}")
                                print(f"  Total entries: {entry_count}\n")
                            else:
                                print(
                                    f"✗ Error: {response.get('message', 'Unknown error')}\n"
                                )
                        else:
                            print("Save cancelled.\n")

                    except KeyboardInterrupt:
                        print("\n\nInterrupted. Goodbye!")
                        break
                    except Exception as e:
                        print(f"✗ Error: {type(e).__name__}: {str(e)}\n")

    except httpx.ConnectError:
        print(f"\n✗ Error: Could not connect to server at {SERVER_URL}")
        print("Make sure the MCP server is running:")
        print("  /path/to/venv/bin/python src/server.py")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {type(e).__name__}: {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
