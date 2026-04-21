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
    result = qsnctf_handle.get_practice_challenge_types(race_id=5)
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

@mcp.tool(description="下发/开启/启动练习场题目容器/Docker/环境以获取URL")
def issue_container_url(challenge_id: int) -> str:
    """
       下发/开启/启动练习场题目容器URL。
       如果用户只给了题目名称，你需要先使用 get_practice_challenges 获取题目ID。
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

@mcp.tool(description="获取练习场已开启的容器列表")
def get_container_list() -> str:
    """
       获取练习场已开启的容器列表。

       返回:
           容器列表信息
       """
    logger.info("正在获取练习场已开启的容器列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_container_list(id=5)
    return result

@mcp.tool(description="删除练习场已开启的容器，容器的ID可以在查询容器列表时获取")
def del_container(container_id: str) -> str:
    """
       删除练习场已开启的容器。

       参数:
           container_id: 容器ID
       返回:
           删除结果信息
       """
    logger.info("正在删除练习场已开启的容器")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.del_container(container_id)
    return result

@mcp.tool(description="获取练习场解题动态列表")
def get_dynamic(page: int = 1, page_size: int = 20) -> str:
    """
       获取练习场解题动态列表。

       参数:
           page: 页码 （可选）
           page_size: 每页数量 （可选）
       返回:
           动态列表信息
       """
    logger.info("正在获取练习场解题动态列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_dynamic(id=5, page=page, page_size=page_size)
    return result

@mcp.tool(description="获取首页通知列表")
def get_index_notice(page: int = 1, page_size: int = 6) -> str:
    """
       获取首页通知列表。

       参数:
           page: 页码 （可选）
           page_size: 每页数量 （可选）
       返回:
           首页通知列表信息
       """
    logger.info("正在获取首页通知列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_index_notice(id=5, page=page, page_size=page_size)
    return result

@mcp.tool(description="获取练习场排行榜")
def get_score_leaderboard(page: int = 1, page_size: int = 20) -> str:
    """
       获取练习场排行榜。

       参数:
           page: 页码 （可选）
           page_size: 每页数量 （可选）
       返回:
           排行榜信息
       """
    logger.info("正在获取练习场排行榜")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_score_leaderboard(id=5, page=page, page_size=page_size)
    return result

@mcp.tool(description="获取练习场金币列表")
def get_gold_coin_summary(page: int = 1, page_size: int = 20) -> str:
    """
       获取练习场金币列表。

       参数:
           page: 页码 （可选）
           page_size: 每页数量 （可选）
       返回:
           金币列表信息
       """
    logger.info("正在获取练习场金币列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_gold_coin_summary(id=5, page=page, page_size=page_size)
    return result

@mcp.tool(description="获取竞赛/赛事标签")
def get_race_tags() -> str:
    """
       获取竞赛/赛事标签。

       返回:
           竞赛/赛事标签列表信息
       """
    logger.info("正在获取竞赛/赛事标签")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_tags()
    return result

@mcp.tool(description="获取竞赛/赛事列表")
def get_race_list() -> str:
    """
       获取竞赛/赛事列表。

       返回:
           竞赛/赛事列表信息
       """
    logger.info("正在获取竞赛/赛事列表")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_raceaces()
    return result


@mcp.tool(description="获取竞赛/赛事团队信息")
def get_race_team_info(race_id: int) -> str:
    """
       获取竞赛/赛事团队信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛/赛事团队信息
       """
    logger.info("正在获取竞赛/赛事团队信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_team_info(race_id)
    return result

@mcp.tool(description="获取竞赛/赛事重要通知信息")
def get_race_important_notice(race_id: int) -> str:
    """
       获取竞赛/赛事重要通知信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛/赛事重要通知信息
       """
    logger.info("正在获取竞赛/赛事重要通知信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_important_notice(race_id)
    return result

@mcp.tool(description="获取竞赛/赛事理论试卷信息")
def get_race_theoretical_paper(race_id: int) -> str:
    """
       获取竞赛/赛事理论试卷信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛/赛事理论试卷信息
       """
    logger.info("正在获取竞赛/赛事理论试卷信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_theoretical_paper(race_id)
    return result

@mcp.tool(description="获取竞赛理论成绩信息")
def get_team_theoretical(race_id: int) -> str:
    """
       获取竞赛理论成绩信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛理论成绩信息
       """
    logger.info("正在获取竞赛理论成绩信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_team_theoretical(race_id)
    return result

@mcp.tool(description="获取竞赛CTF解题动态信息")
def get_team_ctf_dynamic(race_id: int) -> str:
    """
       获取竞赛CTF解题动态信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛CTF解题动态信息
       """
    logger.info("正在获取竞赛CTF解题动态信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_team_ctf_dynamic(race_id)
    return result

@mcp.tool(description="获取赛事CTF题目类型")
def get_race_practice_challenge_types(race_id: int) -> str:
    """
       获取赛事CTF题目类型。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           赛事CTF题目类型信息
       """
    logger.info("正在获取赛事CTF题目类型")
    global qsnctf_handle    

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_practice_challenge_types(race_id)
    return result

@mcp.tool(description="获取赛事中靶场题目类型")
def get_target_challenge_types(race_id: int) -> str:
    """
       获取赛事中靶场题目类型。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           赛事中靶场题目类型信息
       """
    logger.info("正在获取赛事中靶场题目类型")   
    global qsnctf_handle    

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_target_challenge_types(race_id)
    return result

@mcp.tool(description="获取赛事中CTF题目")
def get_race_ctf_challenge(race_id: int) -> str:
    """
       获取赛事中CTF题目。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           赛事中CTF题目信息
       """
    logger.info("正在获取赛事中CTF题目")
    global qsnctf_handle    

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_ctf_challenge(race_id)
    return result


@mcp.tool(description="提交赛事中CTF题目FLAG")
def submit_race_flag(challenge_id: int, flag: str, id: int) -> str:
    """
       提交赛事中CTF题目FLAG。

       参数:
           challenge_id: 赛事中CTF题目ID （必填） 可先从 get_race_ctf_challenge 获取题目ID
           flag: 提交的FLAG
           id: 赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           提交结果信息
       """
    logger.info("正在提交赛事中CTF题目FLAG")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.submit_flag(challenge_id, id=id, flag=flag)
    return result

@mcp.tool(description="下发/开启/启动赛事中CTF题目容器/Docker/环境以获取URL")
def issue_race_container_url(challenge_id: int, id: int) -> str:
    """
       下发/开启/启动赛事中CTF题目容器URL。
       如果用户只给了题目名称，你需要先使用 get_race_ctf_challenge 获取题目ID。
       参数:
           challenge_id: 赛事中CTF题目ID （必填） 可先从 get_race_ctf_challenge 获取题目ID
           id: 赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           下发结果信息
       """
    logger.info("正在下发赛事中CTF题目容器URL")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.start_container(challenge_id, id=id)
    return result

@mcp.tool(description="获取竞赛理论考试信息")
def get_race_theoretical_info(race_id: int) -> str:
    """
       获取竞赛理论考试信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛理论考试信息
       """
    logger.info("正在获取竞赛理论考试信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_race_theoretical_info(race_id)
    return result

@mcp.tool(description="获取竞赛理论考试题目")
def get_theoretical_questions(race_id: int) -> str:
    """
       获取竞赛理论考试题目。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           竞赛理论考试题目信息
       """
    logger.info("正在获取竞赛理论考试题目")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_theoretical_questions(race_id)
    return result

@mcp.tool(description="开始竞赛理论考试")
def start_theoretical_exam(race_id: int) -> str:
    """
       开始竞赛理论考试。   
       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           开始考试信息
       """
    logger.info("正在开始竞赛理论考试")
    global qsnctf_handle
    

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.start_theoretical_exam(race_id)
    return result

@mcp.tool(description="提交竞赛理论考试答案")
def submit_theoretical_answer(race_id: int, record_id: int, question_id: int, choice_ids: list) -> str:
    """
       提交竞赛理论考试答案。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           record_id: 记录ID （必填） 可先从 get_theoretical_questions 获取记录ID
           question_id: 题目ID （必填） 可先从 get_theoretical_questions 获取题目ID
           choice_ids: 选择的选项ID列表 （必填） 可先从 get_theoretical_questions 获取选项ID
       返回:
           提交结果信息
       """
    logger.info("正在提交竞赛理论考试答案")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.submit_theoretical_answer(race_id, record_id, question_id, choice_ids)
    return result

@mcp.tool(description="获取赛事中竞赛理论考试结果")
def get_theoretical_result(record_id: int) -> str:
    """
       获取赛事中竞赛理论考试结果。

       参数:
           record_id: 记录ID （必填） 可先从 get_theoretical_questions 获取记录ID
       返回:
           竞赛理论考试结果信息
       """
    logger.info("正在获取赛事中竞赛理论考试结果")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_theoretical_result(record_id)
    return result

@mcp.tool(description="获取赛事中靶场团队信息")
def get_target_team_info(race_id: int) -> str:
    """
       获取赛事中靶场团队信息。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
       返回:
           针场团队信息
       """
    logger.info("正在获取赛事中靶场团队信息")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_target_team_info(race_id)
    return result

@mcp.tool(description="获取赛事中靶场题目")
def get_target_challenges(race_id: int, page: int = 1, page_size: int = 8) -> str:
    """
       获取赛事中靶场题目。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           page: 页码 （可选） 默认1
           page_size: 每页数量 （可选） 默认8
       返回:
           针场题目信息
       """
    logger.info("正在获取赛事中靶场题目")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_target_challenges(race_id, page, page_size)
    return result

@mcp.tool(description="启动赛事中靶场题目")
def start_target_vm(race_id: int, challenge_id: int) -> str:
    """
       启动赛事中靶场题目。
       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           challenge_id: 题目ID （必填） 可先从 get_target_challenges 获取题目ID
       返回:
           启动结果信息
       """
    logger.info("正在启动赛事中靶场题目")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.start_target_vm(race_id, challenge_id)
    return result

@mcp.tool(description="获取赛事中靶场题目任务详情")
def get_target_detail(race_id: int, challenge_id: int) -> str:
    """
       获取赛事中靶场题目任务详情。

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           challenge_id: 题目ID （必填） 可先从 get_target_challenges 获取题目ID
       返回:
           针场题目任务详情信息
       """
    logger.info("正在获取赛事中靶场题目详情")
    global qsnctf_handle

    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_target_detail(race_id, challenge_id)
    return result


@mcp.tool(description="完成赛事中靶场题目后进行校验")
def check_target_task(race_id: int, challenge_id: int, task_id: int, vm_id: int) -> str:
    """
       完成赛事中靶场题目任务进行校验。 

       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           challenge_id: 题目ID （必填） 可先从 get_target_challenges 获取题目ID
           task_id: 任务ID （必填） 可先从 get_target_detail 获取任务ID
           vm_id: 虚拟机ID （必填） 启动历史记录中搜索获取虚拟机ID
       返回:
           提交结果信息
       """
    logger.info("正在完成赛事中靶场题目任务校验")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.check_target_task(race_id, challenge_id, task_id, vm_id)
    return result

@mcp.tool(description="提交赛事中靶场题目任务答案")
def submit_target_flag(race_id: int, challenge_id: int, task_id: int, flag: str) -> str:
    f"""
       提交赛事中靶场题目任务答案。 
       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
           challenge_id: 题目ID （必填） 可先从 get_target_challenges 获取题目ID
           task_id: 任务ID （必填） 可先从 get_target_detail 获取任务ID
           flag: 答案 （必填） 
       返回:
           提交结果信息
       """
    logger.info("正在提交赛事中靶场题目任务答案")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.submit_target_flag(race_id, challenge_id, task_id, flag)
    return result

@mcp.tool(description="获取赛事中已开启靶场列表")
def get_target_vm_list(race_id: int) -> str:
    """
       获取赛事中已开启靶场列表。
       参数:
           race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID

       返回:
           针场列表信息
       """
    logger.info("正在获取赛事中已开启靶场列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    result = qsnctf_handle.get_target_vm_list(race_id)  
    return result

@mcp.tool(description="销毁已开启的靶场靶机")
def destroy_target_vm(vm_id: int) -> str:
    """
    销毁指定的靶场靶机。

    参数:
        vm_id: 靶机ID（必填） 可从 get_target_vm_list 获取

    返回:
        销毁结果（原始JSON）
    """
    logger.info(f"正在销毁靶机 vm_id={vm_id}")

    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"

    result = qsnctf_handle.destroy_target_vm(vm_id)
    return result


@mcp.tool(description="续期已开启的靶场靶机")
def renew_target_vm(vm_id: int) -> str:
    """
    续期指定的靶场靶机。

    参数:
        vm_id: 靶机ID（必填） 可从 get_target_vm_list 获取

    返回:
        续期结果（原始JSON）
    """
    logger.info(f"正在续期靶机 vm_id={vm_id}")

    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"

    result = qsnctf_handle.renew_target_vm(vm_id)
    return result

@mcp.tool(description="获取比赛公告")
def get_race_notice(race_id: int, page: int = 1, page_size: int = 10) -> str:
    """
    获取比赛公告

    参数:
        race_id: 比赛ID
        page: 页码
        page_size: 每页数量

    返回:
        公告列表
    """
    logger.info("正在获取比赛公告")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"

    return qsnctf_handle.get_race_notice(race_id, page, page_size)


@mcp.tool(description="获取反作弊监控预警（原始JSON）")
def get_repeat_user(race_id: int, page: int = 1, page_size: int = 15) -> str:
    """
    获取反作弊监控预警

    参数:
        race_id: 比赛ID
        page: 页码
        page_size: 每页数量

    返回:
        原始JSON
    """
    logger.info("正在获取反作弊监控预警")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"

    return qsnctf_handle.get_repeat_user(race_id, page, page_size)

# ========================
# 解题榜单
# ========================
@mcp.tool(description="获取解题榜单（Solving Leaderboard）")
def get_solving_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取解题榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        解题榜单
    """
    logger.info("正在获取解题榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_solving_leaderboard(race_id, page, page_size)


# ========================
# 题目榜单
# ========================
@mcp.tool(description="获取题目榜单（Question Leaderboard）")
def get_question_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取题目榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        题目榜单
    """
    logger.info("正在获取题目榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_question_leaderboard(race_id, page, page_size)


# ========================
# 积分榜单
# ========================
@mcp.tool(description="获取赛事积分榜单（Score Leaderboard）")
def get_race_score_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事积分榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        积分榜单
    """
    logger.info("正在获取赛事积分榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_score_leaderboard(race_id, page, page_size)


# ========================
# 单人榜单
# ========================
@mcp.tool(description="获取赛事单人榜单（Individual Leaderboard）")
def get_race_individual_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事单人榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        单人榜单
    """
    logger.info("正在获取赛事单人榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_individual_leaderboard(race_id, page, page_size)


# ========================
# 理论榜单
# ========================
@mcp.tool(description="获取赛事理论榜单（Theory Leaderboard）")
def get_race_theory_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事理论榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        理论榜单
    """
    logger.info("正在获取赛事理论榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_theory_leaderboard(race_id, page, page_size)


# ========================
# 靶场榜单
# ========================
@mcp.tool(description="获取赛事靶场榜单（Target Leaderboard）")
def get_race_target_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事靶场榜单

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        靶场榜单
    """
    logger.info("正在获取赛事靶场榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_leaderboard(race_id, page, page_size)


# ========================
# 总榜
# ========================
@mcp.tool(description="获取赛事总榜（Overall Leaderboard）")
def get_race_overall_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事总榜

    参数:
        race_id: 竞赛/赛事ID （必填） 可先从 get_race_list 获取竞赛/赛事ID
        page: 页码
        page_size: 每页数量

    返回:
        竞赛总榜
    """
    logger.info("正在获取赛事总榜")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_overall_leaderboard(race_id, page, page_size)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")