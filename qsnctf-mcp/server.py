#!/usr/bin/env python
"""QSNCTF-MCP - 青少年CTF的官方MCP服务器"""

import structlog
from datetime import datetime
from mcp.server.fastmcp import FastMCP
import qsnctf_platform

logger = structlog.get_logger(__name__)
mcp = FastMCP("QSNCTF-MCP")


@mcp.tool(description="获取当前的日期及时间")
def get_current_time() -> str:
    """
       获取当前日期和时间。

       返回:
           以格式化字符串形式返回当前日期和时间信息
       """
    logger.info("正在获取当前时间")

    now = datetime.now()

    result = f"""Current Date: {now.strftime('%Y-%m-%d')}
    Current Time: {now.strftime('%H:%M:%S')}
    ISO Format: {now.isoformat()}
    Timezone: {now.tzinfo}
    Timestamp: {now.timestamp()}"""

    return result

@mcp.tool(description="获取平台信息")
def get_platform_info() -> str:
    """
       获取平台信息。

       返回:
           以格式化字符串形式返回平台信息
       """
    logger.info("正在获取平台信息")
    result = qsnctf_platform.get_platform_info()

    return result



if __name__ == "__main__":
    mcp.run(transport="streamable-http")