"""PythonAnywhere MCP Server - Full API integration."""

import os
import json
from typing import Any
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Configuration
API_TOKEN = os.environ.get("PYTHONANYWHERE_API_TOKEN", "")
USERNAME = os.environ.get("PYTHONANYWHERE_USERNAME", "")
HOST = os.environ.get("PYTHONANYWHERE_HOST", "www.pythonanywhere.com")  # or eu.pythonanywhere.com

BASE_URL = f"https://{HOST}/api/v0/user/{USERNAME}"
BASE_URL_V1 = f"https://{HOST}/api/v1/user/{USERNAME}"

server = Server("pythonanywhere-mcp")


def get_headers() -> dict[str, str]:
    """Get authorization headers."""
    return {"Authorization": f"Token {API_TOKEN}"}


async def make_request(
    method: str,
    endpoint: str,
    data: dict | None = None,
    files: dict | None = None,
    params: dict | None = None,
    use_v1: bool = False,
) -> dict[str, Any]:
    """Make an API request to PythonAnywhere."""
    if not API_TOKEN:
        return {"error": "PYTHONANYWHERE_API_TOKEN environment variable not set"}
    if not USERNAME:
        return {"error": "PYTHONANYWHERE_USERNAME environment variable not set"}

    base = BASE_URL_V1 if use_v1 else BASE_URL
    url = f"{base}{endpoint}"

    async with httpx.AsyncClient() as client:
        try:
            if method == "GET":
                response = await client.get(url, headers=get_headers(), params=params, timeout=30)
            elif method == "POST":
                if files:
                    response = await client.post(url, headers=get_headers(), files=files, timeout=60)
                else:
                    response = await client.post(url, headers=get_headers(), json=data, timeout=30)
            elif method == "PUT":
                response = await client.put(url, headers=get_headers(), json=data, timeout=30)
            elif method == "PATCH":
                response = await client.patch(url, headers=get_headers(), json=data, timeout=30)
            elif method == "DELETE":
                response = await client.delete(url, headers=get_headers(), params=params, timeout=30)
            else:
                return {"error": f"Unsupported method: {method}"}

            if response.status_code == 204:
                return {"success": True, "message": "Operation completed successfully"}

            try:
                return response.json()
            except json.JSONDecodeError:
                return {"status_code": response.status_code, "text": response.text}

        except httpx.RequestError as e:
            return {"error": str(e)}


# === TOOL DEFINITIONS ===

TOOLS = [
    # CPU
    Tool(
        name="get_cpu_usage",
        description="Get CPU quota information including daily limit, usage, and reset time",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    # Consoles
    Tool(
        name="list_consoles",
        description="List all your consoles on PythonAnywhere",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="create_console",
        description="Create a new console",
        inputSchema={
            "type": "object",
            "properties": {
                "executable": {"type": "string", "description": "e.g., python3.10, bash"},
                "arguments": {"type": "string", "description": "Arguments to pass"},
                "working_directory": {"type": "string", "description": "Working directory path"},
            },
            "required": ["executable"],
        },
    ),
    Tool(
        name="get_console",
        description="Get details of a specific console",
        inputSchema={
            "type": "object",
            "properties": {"console_id": {"type": "integer", "description": "Console ID"}},
            "required": ["console_id"],
        },
    ),
    Tool(
        name="kill_console",
        description="Kill/delete a console",
        inputSchema={
            "type": "object",
            "properties": {"console_id": {"type": "integer", "description": "Console ID"}},
            "required": ["console_id"],
        },
    ),
    Tool(
        name="get_console_output",
        description="Get the latest output from a console (~500 chars)",
        inputSchema={
            "type": "object",
            "properties": {"console_id": {"type": "integer", "description": "Console ID"}},
            "required": ["console_id"],
        },
    ),
    Tool(
        name="send_console_input",
        description="Send input/command to a console",
        inputSchema={
            "type": "object",
            "properties": {
                "console_id": {"type": "integer", "description": "Console ID"},
                "input": {"type": "string", "description": "Input to send (include \\n for enter)"},
            },
            "required": ["console_id", "input"],
        },
    ),
    # Files
    Tool(
        name="get_file",
        description="Download/retrieve a file from PythonAnywhere",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Full path e.g., /home/username/file.py"}},
            "required": ["path"],
        },
    ),
    Tool(
        name="upload_file",
        description="Upload a file to PythonAnywhere",
        inputSchema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Destination path e.g., /home/username/file.py"},
                "content": {"type": "string", "description": "File content to upload"},
            },
            "required": ["path", "content"],
        },
    ),
    Tool(
        name="delete_file",
        description="Delete a file from PythonAnywhere",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Full path to delete"}},
            "required": ["path"],
        },
    ),
    Tool(
        name="list_directory",
        description="List contents of a directory",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Directory path e.g., /home/username/"}},
            "required": ["path"],
        },
    ),
    Tool(
        name="share_file",
        description="Share a file and get a public link",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Path to share"}},
            "required": ["path"],
        },
    ),
    Tool(
        name="get_sharing_status",
        description="Check if a file is shared",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Path to check"}},
            "required": ["path"],
        },
    ),
    Tool(
        name="stop_sharing",
        description="Stop sharing a file",
        inputSchema={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Path to stop sharing"}},
            "required": ["path"],
        },
    ),
    # Webapps
    Tool(
        name="list_webapps",
        description="List all your web applications",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="create_webapp",
        description="Create a new web application",
        inputSchema={
            "type": "object",
            "properties": {
                "domain_name": {"type": "string", "description": "Domain name for the webapp"},
                "python_version": {"type": "string", "description": "Python version e.g., python310"},
            },
            "required": ["domain_name", "python_version"],
        },
    ),
    Tool(
        name="get_webapp",
        description="Get configuration of a web application",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="update_webapp",
        description="Update web application configuration",
        inputSchema={
            "type": "object",
            "properties": {
                "domain_name": {"type": "string", "description": "Domain name"},
                "python_version": {"type": "string", "description": "Python version"},
                "source_directory": {"type": "string", "description": "Source directory"},
                "virtualenv_path": {"type": "string", "description": "Virtualenv path"},
                "force_https": {"type": "boolean", "description": "Force HTTPS"},
            },
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="delete_webapp",
        description="Delete a web application",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="reload_webapp",
        description="Reload a web application",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="enable_webapp",
        description="Enable a web application",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="disable_webapp",
        description="Disable a web application",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="setup_ssl",
        description="Setup Let's Encrypt SSL for a webapp",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    # Static Files
    Tool(
        name="list_static_files",
        description="List static file mappings for a webapp",
        inputSchema={
            "type": "object",
            "properties": {"domain_name": {"type": "string", "description": "Domain name"}},
            "required": ["domain_name"],
        },
    ),
    Tool(
        name="add_static_file",
        description="Add a static file mapping",
        inputSchema={
            "type": "object",
            "properties": {
                "domain_name": {"type": "string", "description": "Domain name"},
                "url": {"type": "string", "description": "URL path e.g., /static/"},
                "path": {"type": "string", "description": "Directory path on disk"},
            },
            "required": ["domain_name", "url", "path"],
        },
    ),
    Tool(
        name="delete_static_file",
        description="Delete a static file mapping",
        inputSchema={
            "type": "object",
            "properties": {
                "domain_name": {"type": "string", "description": "Domain name"},
                "static_id": {"type": "integer", "description": "Static file mapping ID"},
            },
            "required": ["domain_name", "static_id"],
        },
    ),
    # Scheduled Tasks
    Tool(
        name="list_scheduled_tasks",
        description="List all scheduled tasks",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="create_scheduled_task",
        description="Create a new scheduled task",
        inputSchema={
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Command to run"},
                "hour": {"type": "integer", "description": "Hour (0-23) for daily tasks"},
                "minute": {"type": "integer", "description": "Minute (0-59)"},
                "interval": {"type": "string", "description": "daily or hourly"},
                "description": {"type": "string", "description": "Task description"},
                "enabled": {"type": "boolean", "description": "Whether task is enabled"},
            },
            "required": ["command", "hour", "minute"],
        },
    ),
    Tool(
        name="get_scheduled_task",
        description="Get details of a scheduled task",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    Tool(
        name="update_scheduled_task",
        description="Update a scheduled task",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID"},
                "command": {"type": "string", "description": "Command to run"},
                "hour": {"type": "integer", "description": "Hour (0-23)"},
                "minute": {"type": "integer", "description": "Minute (0-59)"},
                "interval": {"type": "string", "description": "daily or hourly"},
                "enabled": {"type": "boolean", "description": "Whether task is enabled"},
            },
            "required": ["task_id"],
        },
    ),
    Tool(
        name="delete_scheduled_task",
        description="Delete a scheduled task",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    # Always-On Tasks
    Tool(
        name="list_always_on_tasks",
        description="List all always-on tasks",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="create_always_on_task",
        description="Create a new always-on task",
        inputSchema={
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Command to run"},
                "description": {"type": "string", "description": "Task description"},
                "enabled": {"type": "boolean", "description": "Whether task is enabled"},
            },
            "required": ["command"],
        },
    ),
    Tool(
        name="get_always_on_task",
        description="Get details of an always-on task",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    Tool(
        name="restart_always_on_task",
        description="Restart an always-on task",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    Tool(
        name="delete_always_on_task",
        description="Delete an always-on task",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    # System
    Tool(
        name="get_system_image",
        description="Get current and available system images",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
    Tool(
        name="set_system_image",
        description="Set the system image",
        inputSchema={
            "type": "object",
            "properties": {"system_image": {"type": "string", "description": "System image name"}},
            "required": ["system_image"],
        },
    ),
    Tool(
        name="get_python_versions",
        description="Get default Python version info",
        inputSchema={"type": "object", "properties": {}, "required": []},
    ),
]


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return available tools."""
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Execute a tool."""
    result: dict[str, Any] = {}

    # CPU
    if name == "get_cpu_usage":
        result = await make_request("GET", "/cpu/")

    # Consoles
    elif name == "list_consoles":
        result = await make_request("GET", "/consoles/")
    elif name == "create_console":
        data = {"executable": arguments["executable"]}
        if "arguments" in arguments:
            data["arguments"] = arguments["arguments"]
        if "working_directory" in arguments:
            data["working_directory"] = arguments["working_directory"]
        result = await make_request("POST", "/consoles/", data=data)
    elif name == "get_console":
        result = await make_request("GET", f"/consoles/{arguments['console_id']}/")
    elif name == "kill_console":
        result = await make_request("DELETE", f"/consoles/{arguments['console_id']}/")
    elif name == "get_console_output":
        result = await make_request("GET", f"/consoles/{arguments['console_id']}/get_latest_output/")
    elif name == "send_console_input":
        result = await make_request(
            "POST",
            f"/consoles/{arguments['console_id']}/send_input/",
            data={"input": arguments["input"]},
        )

    # Files
    elif name == "get_file":
        result = await make_request("GET", f"/files/path{arguments['path']}")
    elif name == "upload_file":
        async with httpx.AsyncClient() as client:
            url = f"{BASE_URL}/files/path{arguments['path']}"
            files = {"content": ("file", arguments["content"].encode())}
            response = await client.post(url, headers=get_headers(), files=files, timeout=60)
            try:
                result = response.json()
            except json.JSONDecodeError:
                result = {"status_code": response.status_code, "message": "File uploaded" if response.status_code in (200, 201) else response.text}
    elif name == "delete_file":
        result = await make_request("DELETE", f"/files/path{arguments['path']}")
    elif name == "list_directory":
        result = await make_request("GET", "/files/tree/", params={"path": arguments["path"]})
    elif name == "share_file":
        result = await make_request("POST", "/files/sharing/", data={"path": arguments["path"]})
    elif name == "get_sharing_status":
        result = await make_request("GET", "/files/sharing/", params={"path": arguments["path"]})
    elif name == "stop_sharing":
        result = await make_request("DELETE", "/files/sharing/", params={"path": arguments["path"]})

    # Webapps
    elif name == "list_webapps":
        result = await make_request("GET", "/webapps/")
    elif name == "create_webapp":
        result = await make_request(
            "POST",
            "/webapps/",
            data={"domain_name": arguments["domain_name"], "python_version": arguments["python_version"]},
        )
    elif name == "get_webapp":
        result = await make_request("GET", f"/webapps/{arguments['domain_name']}/")
    elif name == "update_webapp":
        data = {}
        for key in ["python_version", "source_directory", "virtualenv_path", "force_https"]:
            if key in arguments:
                data[key] = arguments[key]
        result = await make_request("PATCH", f"/webapps/{arguments['domain_name']}/", data=data)
    elif name == "delete_webapp":
        result = await make_request("DELETE", f"/webapps/{arguments['domain_name']}/")
    elif name == "reload_webapp":
        result = await make_request("POST", f"/webapps/{arguments['domain_name']}/reload/")
    elif name == "enable_webapp":
        result = await make_request("POST", f"/webapps/{arguments['domain_name']}/enable/")
    elif name == "disable_webapp":
        result = await make_request("POST", f"/webapps/{arguments['domain_name']}/disable/")
    elif name == "setup_ssl":
        result = await make_request(
            "POST",
            f"/webapps/{arguments['domain_name']}/ssl/",
            data={"cert_type": "letsencrypt-auto-renew"},
        )

    # Static Files
    elif name == "list_static_files":
        result = await make_request("GET", f"/webapps/{arguments['domain_name']}/static_files/")
    elif name == "add_static_file":
        result = await make_request(
            "POST",
            f"/webapps/{arguments['domain_name']}/static_files/",
            data={"url": arguments["url"], "path": arguments["path"]},
        )
    elif name == "delete_static_file":
        result = await make_request(
            "DELETE",
            f"/webapps/{arguments['domain_name']}/static_files/{arguments['static_id']}/",
        )

    # Scheduled Tasks
    elif name == "list_scheduled_tasks":
        result = await make_request("GET", "/schedule/")
    elif name == "create_scheduled_task":
        data = {
            "command": arguments["command"],
            "hour": arguments["hour"],
            "minute": arguments["minute"],
        }
        for key in ["interval", "description", "enabled"]:
            if key in arguments:
                data[key] = arguments[key]
        result = await make_request("POST", "/schedule/", data=data)
    elif name == "get_scheduled_task":
        result = await make_request("GET", f"/schedule/{arguments['task_id']}/")
    elif name == "update_scheduled_task":
        data = {}
        for key in ["command", "hour", "minute", "interval", "enabled"]:
            if key in arguments:
                data[key] = arguments[key]
        result = await make_request("PATCH", f"/schedule/{arguments['task_id']}/", data=data)
    elif name == "delete_scheduled_task":
        result = await make_request("DELETE", f"/schedule/{arguments['task_id']}/")

    # Always-On Tasks
    elif name == "list_always_on_tasks":
        result = await make_request("GET", "/always_on/")
    elif name == "create_always_on_task":
        data = {"command": arguments["command"]}
        for key in ["description", "enabled"]:
            if key in arguments:
                data[key] = arguments[key]
        result = await make_request("POST", "/always_on/", data=data)
    elif name == "get_always_on_task":
        result = await make_request("GET", f"/always_on/{arguments['task_id']}/")
    elif name == "restart_always_on_task":
        result = await make_request("POST", f"/always_on/{arguments['task_id']}/restart/")
    elif name == "delete_always_on_task":
        result = await make_request("DELETE", f"/always_on/{arguments['task_id']}/")

    # System
    elif name == "get_system_image":
        result = await make_request("GET", "/system_image/")
    elif name == "set_system_image":
        result = await make_request("PATCH", "/system_image/", data={"system_image": arguments["system_image"]})
    elif name == "get_python_versions":
        result = await make_request("GET", "/default_python_version/")

    else:
        result = {"error": f"Unknown tool: {name}"}

    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def run():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main():
    """Entry point."""
    import asyncio
    asyncio.run(run())


if __name__ == "__main__":
    main()
