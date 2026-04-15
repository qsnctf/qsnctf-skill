#!/usr/bin/env python
"""QSNCTF-MCP - 青少年CTF的官方MCP服务器"""

from pydoc import describe
import structlog
from datetime import datetime
from mcp.server.fastmcp import FastMCP
import qsnctf_platform

logger = structlog.get_logger(__name__)
mcp = FastMCP("QSNCTF-MCP")

# 全局句柄
qsnctf_handle = None

@mcp.tool(description="获取青少年CTF服务器的当前日期及时间")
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

@mcp.tool(description="获取青少年CTF的平台信息")
def get_platform_info() -> str:
    """
       获取平台信息。

       返回:
           以格式化字符串形式返回平台信息
       """
    logger.info("正在获取平台信息")
    result = qsnctf_platform.get_platform_info()

    return result

@mcp.tool(description="验证青少年CTF的Bearer Token并查看个人信息")
def verify_token(token: str) -> str:
    """
       验证Bearer Token。

       返回:
           验证结果信息
       """
    logger.info("正在验证Bearer Token")
    global qsnctf_handle
    qsnctf_handle = qsnctf_platform.PlatformExecute(token)
    result = qsnctf_handle.verify_token()
    return result

@mcp.tool(description="获取青少年CTF平台签到状态")
def sign_in_status() -> str:
    """
       获取签到状态。

       返回:
           签到状态信息
       """
    logger.info("正在获取签到状态")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.sign_in_status()
    return result


@mcp.tool(description="青少年CTF平台签到")
def sign_in() -> str:
    """
       签到。

       返回:
           签到结果信息
       """
    logger.info("正在签到")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.sign_in_platform()
    return result

@mcp.tool(description="获取青少年CTF平台热门题目标签")
def get_popular_challenge_tags() -> str:
    """
       获取热门题目标签。

       返回:
           热门题目标签信息
       """
    logger.info("正在获取热门题目标签")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_popular_challenge_tags()
    return result



if __name__ == "__main__":
    mcp.run(transport="streamable-http")