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
    result = qsnctf_platform.get_platform_settings()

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

@mcp.tool(description="获取青少年CTF平台练习场的题目类型/分类")
def get_practice_challenge_types() -> str:
    """
       获取练习场题目类型/分类。

       返回:
           练习场题目类型信息
       """
    logger.info("正在获取练习场题目类型")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_practice_challenge_types()
    return result


@mcp.tool(description="获取青少年CTF平台练习场的题目列表，支持查询、分类（需ID）、难度等级等")
def get_practice_challenges(category_id: int = None, difficulty: int = None, keyword: str = None, user_answer: bool = None, user_favorite: bool = None, tag_ids: str = None) -> str:
    """
       获取练习场题目列表。

       参数:
           category_id: 题目分类ID （可选）
           difficulty: 难度等级 1-10 （可选）
           keyword: 搜索关键词（标题） （可选）
           user_answer: 是否已解答 （可选） true: 已解答, false: 未解答
           user_favorite: 是否收藏题目 （可选） true: 收藏, false: 不收藏
           tag_ids: 题目标签ID列表（逗号分隔） （可选）

       返回:
           练习场题目列表信息
       """
    logger.info("正在获取练习场题目列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_practice_challenges(
        category_id=category_id,
        difficulty=difficulty,
        keyword=keyword,
        user_answer=user_answer,
        user_favorite=user_favorite,
        tag_ids=tag_ids
    )
    return result

@mcp.tool(description="提交练习场题目FLAG")
def submit_flag(challenge_id: int, flag: str) -> str:
    """
       提交练习场题目FLAG。

       参数:
           challenge_id: 练习场题目ID
           flag: 提交的FLAG
       返回:
           提交结果信息
       """
    logger.info("正在提交练习场题目FLAG")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.submit_flag(challenge_id, id=5, flag=flag)
    return result

@mcp.tool(description="下发练习场题目容器/Docker/环境以获取URL")
def issue_container_url(challenge_id: int) -> str:
    """
       下发练习场题目容器URL。

       参数:
           challenge_id: 练习场题目ID
       返回:
           下发结果信息
       """
    logger.info("正在下发练习场题目容器URL")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.start_container(challenge_id, id=5)
    return result



if __name__ == "__main__":
    mcp.run(transport="streamable-http")