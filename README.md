# 青少年CTF MCP
这是青少年CTF的官方MCP服务器，用于提供与平台交互的接口。

# 启动服务器
在项目的`qsnctf-mcp`目录下执行以下命令启动服务器：
```
python server.py
```
依赖：
- requests
- mcp[cli]
- structlog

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

# 调试说明

在客户端如Trae、Cherry Studio等客户端中导入，随后开始对话后给出当前登录的Token，即可开始调试。