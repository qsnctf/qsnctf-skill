# 青少年CTF MCP
这是青少年CTF的官方MCP服务器，用于提供与平台交互的接口。

# 开发导入Json

```json
{
  "mcpServers": {
    "qsnctf-mcp": {
      "type": "streamable-http",
      "url": "http://127.0.0.1:8000/mcp",
      "headers": {
        "Content-Type": "application/json"
      }
    }
  }
}
```