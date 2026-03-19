# MCP Chat Session Manager - POC

A proof-of-concept implementation of the Model Context Protocol (MCP) demonstrating server-client communication with persistent data storage.

## Overview

This project implements two MCP components:

1. **MCP Server** (`src/server.py`): An HTTP-based MCP server that manages chat sessions
2. **MCP Client** (`src/client.py`): An interactive CLI client that connects to the server

### Features

- ✅ Persistent session storage with JSON format
- ✅ Automatic timestamping of entries
- ✅ Session management (create, list, retrieve, delete)
- ✅ User confirmation workflow before saving
- ✅ UUID-based session identification
- ✅ HTTP transport for flexible deployment

## Architecture

```
┌─────────────────┐
│   MCP Client    │ (HTTP Client)
│  (src/client.py)│
│                 │
│  User Input → Confirmation → HTTP Call
└────────┬────────┘
         │ HTTP requests
         │ (MCP protocol)
         │
┌────────▼────────┐
│   MCP Server    │ (HTTP Server)
│  (src/server.py)│
│                 │
│  Tools: add,    │ → JSON Files
│  list_sessions, │ → sessions/
│  get_session,   │
│  delete_session │
└─────────────────┘
```

## Data Format

Session files are stored as JSON in `sessions/session_<UUID>.json`:

```json
[
  {
    "timestamp": "2026-02-18T10:30:45.123456Z",
    "content": "User provided text here"
  },
  {
    "timestamp": "2026-02-18T10:31:02.789012Z",
    "content": "Another entry"
  }
]
```

## Setup

### 1. Install Dependencies

```bash
cd poc-mcp
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python src/server.py
```

Expected output:
```
Starting MCP Chat Session Manager Server...
Server will be available at http://localhost:3000
Sessions will be stored in: /path/to/sessions
```

### 3. Start the Client (in another terminal)

```bash
python src/client.py
```

Expected connection:
```
================================================================================
MCP Chat Session Manager - Client
================================================================================
Connecting to server at http://localhost:3000...
✓ Connected successfully!
✓ Available tools: add, list_sessions, get_session, delete_session

> Enter data (or command):
```

## Usage

### Basic Workflow

1. **Enter data to save:**
   ```
   > Enter data (or command): This is important information I want to save
   ```

2. **Review and confirm:**
   ```
   ======================================================================
   Data to save:
   ======================================================================
   This is important information I want to save
   ======================================================================
   Session ID: Will auto-generate new ID
   
   Confirm save? (yes/no): yes
   ```

3. **Data saved:**
   ```
   ✓ Success!
     Session ID: 550e8400-e29b-41d4-a716-446655440000
     File: /path/to/sessions/session_550e8400-e29b-41d4-a716-446655440000.json
     Total entries: 1
   ```

### Client Commands

| Command | Description |
|---------|-------------|
| `<text>` | Save text data to session (with confirmation) |
| `session` | Show current session ID |
| `list` | List all existing sessions |
| `load <session_id>` | Load a specific session |
| `view` | View current session entries |
| `quit` | Exit the client |

### Examples

**List all sessions:**
```
> list
Fetching sessions...
Total sessions: 2

Sessions:
  - 550e8400-e29b-41d4-a716-446655440000: 3 entries
    Last: 2026-02-18T10:35:12.345678Z
  - 660e8400-e29b-41d4-a716-446655440001: 1 entry
    Last: 2026-02-18T10:30:00.123456Z
```

**Load and view a session:**
```
> load 550e8400-e29b-41d4-a716-446655440000
Session ID set to: 550e8400-e29b-41d4-a716-446655440000
✓ Loaded session with 3 entries

> view
Fetching session 550e8400-e29b-41d4-a716-446655440000...

Session: 550e8400-e29b-41d4-a716-446655440000
Entries: 3

Content:

  [1] 2026-02-18T10:30:45.123456Z
      First entry

  [2] 2026-02-18T10:33:12.456789Z
      Second entry

  [3] 2026-02-18T10:35:12.345678Z
      Third entry
```

## Directory Structure

```
poc-mcp/
├── requirements.txt         # Project dependencies
├── README.md               # This file
├── src/
│   ├── server.py           # MCP HTTP Server
│   └── client.py           # MCP HTTP Client
└── sessions/               # Session storage directory
    ├── session_<uuid>.json
    ├── session_<uuid>.json
    └── ...
```

## API Tools Reference

### Server Tools

#### `add(text: str, session_id: str | null) -> AddResponse`

Add content to a session file.

**Parameters:**
- `text` (required): Content to save
- `session_id` (optional): Existing session ID. If not provided, auto-generates UUID

**Returns:**
```json
{
  "success": true,
  "message": "Content added to session 550e8400...",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "file_path": "/path/to/sessions/session_550e8400....json",
  "entry_count": 1
}
```

#### `list_sessions() -> dict`

List all existing sessions.

**Returns:**
```json
{
  "total_sessions": 2,
  "sessions": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "file_path": "/path/to/sessions/session_550e....json",
      "entry_count": 3,
      "last_entry": "2026-02-18T10:35:12.345678Z"
    }
  ]
}
```

#### `get_session(session_id: str) -> dict`

Retrieve all entries from a specific session.

**Returns:**
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "entry_count": 3,
  "entries": [
    {
      "timestamp": "2026-02-18T10:30:45.123456Z",
      "content": "Entry text"
    }
  ]
}
```

#### `delete_session(session_id: str) -> dict`

Delete a session file.

**Returns:**
```json
{
  "success": true,
  "message": "Session 550e8400... deleted"
}
```

## Testing

### Test 1: Basic Save Flow

1. Start server: `python src/server.py`
2. Start client: `python src/client.py`
3. Enter: `Test data`
4. Confirm: `yes`
5. Verify file created in `sessions/`

### Test 2: Append to Existing Session

1. Note the session ID from Test 1
2. In client, run: `load <session_id>`
3. Enter new data
4. Verify entry appended (entry_count increases)

### Test 3: List Sessions

1. In client, run: `list`
2. Verify sessions from Test 1 and 2 appear

### Test 4: Direct Server Testing

Via curl:
```bash
# List tools
curl http://localhost:3000/tools

# Call add tool
curl -X POST http://localhost:3000/call_tool \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "add",
    "arguments": {"text": "Test data"}
  }'
```

## Technical Details

### Technology Stack

- **Framework**: FastMCP (Python MCP SDK)
- **Transport**: HTTP (via Uvicorn/Starlette)
- **Data Format**: JSON
- **Storage**: File system
- **Async**: asyncio (built into MCP SDK)

### MCP Protocol Features Used

- ✅ Tools (add, list_sessions, get_session, delete_session)
- ✅ Tool introspection (list_tools)
- ✅ Structured output (Pydantic models)
- ✅ HTTP transport
- ✅ Async execution

### Session ID Strategy

- Uses `uuid.uuid4()` for auto-generation
- Ensures no collisions between sessions
- Allows user to specify session ID for resumption
- Format: `session_<UUID>.json`

## Troubleshooting

### Server won't start
```
Error: Address already in use
```
Solution: Change port in server.py or stop other services using port 3000

### Client can't connect
```
✗ Error: Could not connect to server at http://localhost:3000
```
Solution: Ensure server is running before starting client

### JSON parsing errors
```
json.JSONDecodeError
```
Solution: Delete corrupted session file and restart

### Permission denied saving files
```
PermissionError: [Errno 13] Permission denied
```
Solution: Ensure `sessions/` directory has write permissions

## Future Enhancements

- [ ] Database backend instead of JSON files
- [ ] Authentication/authorization
- [ ] Session expiration
- [ ] Full-text search across sessions
- [ ] GraphQL API
- [ ] Web UI dashboard
- [ ] Real-time notifications
- [ ] Batch operations
- [ ] Export to multiple formats (CSV, PDF, etc.)

## License

This POC is provided as-is for demonstration purposes.

## References

- [Model Context Protocol (MCP) Documentation](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [FastMCP Documentation](https://mcp.run/fastmcp/)
