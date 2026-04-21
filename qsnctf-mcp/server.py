#!/usr/bin/env python
"""QSNCTF-MCP - 青少年CTF的官方MCP服务器"""

import structlog
from datetime import datetime
from mcp.server.fastmcp import FastMCP
import qsnctf_platform

logger = structlog.get_logger(__name__)
mcp = FastMCP("QSNCTF-MCP")

PRACTICE_RACE_ID = 5

qsnctf_handle = None


# ============================================================
# 第一部分：CTF 知识库与工作流引导
# 这些工具帮助 AI 理解 CTF 概念和平台操作流程
# ============================================================

@mcp.tool(description="【CTF知识库】获取CTF比赛的基础知识、题目类型、FLAG概念等。当用户提到CTF相关术语但你不确定含义时，或需要理解平台功能上下文时调用此工具。")
def ctf_knowledge_base(topic: str = None) -> str:
    """
    CTF知识库，提供CTF比赛的基础知识。

    参数:
        topic: 可选，指定想了解的主题。可选值：basic(CTF基础)、categories(题目分类)、flag(FLAG概念)、platform(平台说明)、workflow(操作流程)。不填则返回全部。

    返回:
        CTF相关知识文本
    """
    knowledge = {
        "basic": """
【CTF基础知识】
CTF（Capture The Flag，夺旗赛）是网络安全领域的技术竞赛形式。
参赛者需要通过破解、分析、逆向等手段找到隐藏的"FLAG"（旗帜）字符串来得分。

青少年CTF平台主要采用解题模式。
""",
        "categories": """
【CTF题目分类】
Web（Web安全）：考察Web应用安全漏洞，如SQL注入、XSS、文件上传、SSRF等。需要访问网页进行分析。
Crypto（密码学）：考察加密算法分析与破解，如RSA、AES、古典密码等。需要数学和编程能力。
Reverse（逆向工程）：考察对可执行文件的分析能力，需要反编译、调试二进制程序。
Pwn（二进制漏洞利用）：考察对程序漏洞的利用能力，如栈溢出、堆利用等。需要理解内存布局。
Misc（杂项）：考察综合能力，如隐写术、流量分析、取证、脚本编写等。
Forensics（数字取证）：考察对磁盘镜像、内存镜像、日志等的分析能力。
Mobile（移动安全）：考察Android/iOS应用的安全分析能力。
Blockchain（区块链安全）：考察智能合约漏洞分析能力。

在青少年CTF平台中，题目分类ID对应上述类别，可通过 get_practice_challenge_types 或 get_race_challenge_types 获取具体分类ID。
""",
        "flag": """
【FLAG概念】
FLAG是CTF比赛中的"答案"，通常是一个特定格式的字符串。

常见FLAG格式：
- flag{...}
- FLAG{...}
- qsnctf{...}
- ctf{...}

提交FLAG是解题的唯一方式。获取FLAG的典型流程：
1. 浏览题目列表，选择一道题目
2. 阅读题目描述，下载附件（如有）
3. 如果题目需要环境，启动容器获取URL
4. 分析题目，找到FLAG
5. 提交FLAG验证答案

注意：每道题目的FLAG都是唯一的，不要尝试猜测FLAG格式。
""",
        "platform": """
【青少年CTF平台说明】
青少年CTF（qsnctf.com）是一个面向青少年的网络安全学习与竞赛平台。

平台两大核心模块：
1. 练习场（Practice）：日常练习区域，题目固定，随时可做，race_id固定为5
2. 赛事（Race）：限时竞赛区域，有开始和结束时间，需要报名后参加，race_id从赛事列表获取

练习场与赛事的关键区别：
- 练习场：个人练习，无时间限制，race_id=5，无需报名
- 赛事：限时竞赛，有时间限制，race_id从 get_race_list 获取，必须先报名才能参赛
- 赛事可能包含：CTF解题、理论考试、靶场攻防三种题型
- 练习场只有CTF解题题型

赛事模式：
- 个人赛（mode=1）：个人独立参赛，使用 join_individual_competition 报名
- 团队赛（mode=0）：组队参赛，需先创建或加入队伍
- 两种模式均可通过 cancel_individual_competition 取消报名

赛事报名流程：
1. get_race_list() 获取赛事列表，查看赛事状态和报名状态
2. 确认赛事的报名时间段（enroll_start_time ~ enroll_end_time）
3. 个人赛：join_individual_competition(race_id) 报名
4. 取消报名：cancel_individual_competition(race_id)，个人赛和团队赛均可取消
5. 报名成功后，赛事开始即可参赛

容器（Docker）说明：
- 部分题目需要启动容器才能访问（如Web题、Pwn题）
- 容器有1小时有效期，到期自动销毁
- 可手动销毁或续期容器
""",
        "workflow": """
【操作流程指南】

一、练习场操作流程：
  1. verify_token → 登录验证
  2. get_practice_challenge_types → 了解题目分类
  3. get_practice_challenges → 浏览题目列表（可按分类/难度/关键词筛选）
  4. 如需环境：issue_practice_container → 启动容器获取URL
  5. 解题后：submit_practice_flag → 提交FLAG
  6. get_practice_container_list → 查看已开启容器
  7. del_practice_container → 删除不需要的容器
  8. renew_practice_container → 续期练习场已开启的容器
  9. get_practice_score_leaderboard → 查看练习场成绩排行榜

二、赛事参与流程：
  1. verify_token → 登录验证
  2. get_race_list → 获取赛事列表，找到目标赛事的race_id
  3. 报名赛事（必须先报名才能参赛）：
     - 个人赛：join_individual_competition(race_id) → 报名
     - 取消报名：cancel_individual_competition(race_id) → 取消（个人赛/团队赛均可）
  4. 根据赛事类型选择参赛方式：
     - CTF解题：get_race_ctf_challenges → issue_race_container → submit_race_flag
     - 理论考试：get_race_theoretical_info → start_theoretical_exam → get_theoretical_questions → submit_theoretical_answer
     - 靶场攻防：get_target_challenges → start_target_vm → check_target_task / submit_target_flag

三、赛事CTF解题流程：
  1. verify_token → 登录验证
  2. get_race_list → 获取赛事列表，找到目标赛事的race_id
  3. join_individual_competition(race_id) → 报名（如未报名）
  4. get_race_challenge_types → 了解赛事题目分类
  5. get_race_ctf_challenges → 浏览赛事CTF题目
  6. 如需环境：issue_race_container → 启动容器获取URL
  7. 解题后：submit_race_flag → 提交FLAG
  8. get_race_container_list → 查看已开启容器
  9. del_race_container → 删除不需要的容器
  10. renew_race_container → 续期赛事已开启的容器

四、赛事理论考试流程：
  1. get_race_theoretical_info → 查看考试信息（时间、题数等）
  2. start_theoretical_exam → 开始考试，获取record_id
  3. get_theoretical_questions → 获取题目和选项
  4. submit_theoretical_answer → 逐题提交答案
  5. get_theoretical_result → 查看考试结果

五、赛事靶场流程：
  1. get_target_team_info → 查看团队信息
  2. get_target_challenges → 浏览靶场题目
  3. start_target_vm → 启动靶机
  4. get_target_detail → 查看题目任务详情
  5. 完成任务后：check_target_task → 校验任务 或 submit_target_flag → 提交FLAG
  6. get_target_vm_list → 查看已开启靶机
  7. destroy_target_vm / renew_target_vm → 销毁/续期靶机
"""
    }

    if topic and topic in knowledge:
        return knowledge[topic]

    return "\n".join(knowledge.values())


@mcp.tool(description="【工作流引导】根据用户意图推荐操作流程。当用户提出模糊需求（如'我想做题'、'帮我参加比赛'）时调用此工具，获取推荐的工具调用顺序。")
def workflow_guide(intent: str) -> str:
    """
    根据用户意图推荐操作流程。

    参数:
        intent: 用户意图描述，如：做题、练习、比赛、签到、排行榜、理论考试、靶场、查看成绩

    返回:
        推荐的操作流程和工具调用顺序
    """
    intent = intent.lower()

    guides = {
        "做题": """
【练习场做题流程】
1. verify_token(token) — 首次使用必须先登录
2. get_practice_challenge_types() — 查看题目分类（Web、Crypto、Reverse等）
3. get_practice_challenges(category_id=分类ID, difficulty=难度) — 浏览题目
4. 如果题目需要环境（Web/Pwn类）：issue_practice_container(challenge_id) — 启动容器
5. submit_practice_flag(challenge_id, flag) — 提交找到的FLAG

提示：如果用户只说了题目名称，先用 get_practice_challenges(keyword=题目名) 搜索获取题目ID。
""",
        "练习": """
【练习场操作流程】
与"做题"流程相同，参见做题流程。
额外操作：
- get_practice_dynamic() — 查看其他人的解题动态
- get_practice_score_leaderboard() — 查看练习场排行榜
- get_practice_gold_coins() — 查看金币记录
- sign_in() — 查看/执行签到
""",
        "比赛": """
【赛事参与流程】
1. verify_token(token) — 首次使用必须先登录
2. get_race_list() — 获取所有赛事，找到目标赛事的race_id
3. 报名赛事（必须先报名才能参赛）：
   - 个人赛：join_individual_competition(race_id) — 报名参加个人赛
   - 取消报名：cancel_individual_competition(race_id) — 取消已报名的赛事（个人赛/团队赛均可）
4. 根据赛事类型选择：
   - CTF解题：get_race_ctf_challenges(race_id) → issue_race_container → submit_race_flag
   - 理论考试：get_race_theoretical_info(race_id) → start_theoretical_exam → get_theoretical_questions → submit_theoretical_answer
   - 靶场攻防：get_target_challenges(race_id) → start_target_vm → check_target_task / submit_target_flag
5. get_race_notice(race_id) — 查看赛事公告
6. 各类排行榜：get_race_solving_leaderboard / get_race_score_leaderboard 等
""",
        "报名": """
【赛事报名流程】
1. verify_token(token) — 首次使用必须先登录
2. get_race_list() — 获取赛事列表，查看赛事的报名状态和报名时间
3. 确认赛事信息：
   - 报名状态：is_enroll（已报名/未报名）
   - 报名时间：enroll_start_time ~ enroll_end_time
   - 赛事模式：mode（1=个人赛，0=团队赛）
4. 报名操作：
   - 个人赛：join_individual_competition(race_id) — 报名
5. 取消报名：
   - cancel_individual_competition(race_id) — 取消已报名的赛事（个人赛和团队赛均可取消）
6. 报名成功后，等待赛事开始即可参赛
""",
        "签到": """
【签到流程】
1. verify_token(token) — 首次使用必须先登录
2. sign_in() — 执行签到
""",
        "排行榜": """
【排行榜查看流程】
练习场排行榜：
- get_practice_score_leaderboard() — 练习场积分排行

赛事排行榜（需要race_id）：
- get_race_solving_leaderboard(race_id) — 解题排行
- get_race_score_leaderboard(race_id) — 积分排行
- get_race_individual_leaderboard(race_id) — 个人排行
- get_race_theory_leaderboard(race_id) — 理论排行
- get_race_target_leaderboard(race_id) — 靶场排行
- get_race_overall_leaderboard(race_id) — 总排行
""",
        "理论考试": """
【理论考试流程】
1. verify_token(token) — 首次使用必须先登录
2. get_race_list() — 获取赛事列表，找到有理论考试的赛事
3. get_race_theoretical_info(race_id) — 查看考试详情（时间、题数、时限等）
4. start_theoretical_exam(race_id) — 开始考试，获取record_id
5. get_theoretical_questions(race_id) — 获取题目和选项
6. submit_theoretical_answer(race_id, record_id, question_id, choice_ids) — 逐题提交
7. get_theoretical_result(record_id) — 查看考试结果
""",
        "靶场": """
【靶场操作流程】
1. verify_token(token) — 首次使用必须先登录
2. get_race_list() — 获取赛事列表，找到有靶场的赛事
3. get_target_team_info(race_id) — 查看团队信息
4. get_target_challenges(race_id) — 浏览靶场题目
5. start_target_vm(race_id, challenge_id) — 启动靶机
6. get_target_detail(race_id, challenge_id) — 查看任务详情
7. 完成任务后：
   - check_target_task(race_id, challenge_id, task_id, vm_id) — 校验任务
   - submit_target_flag(race_id, challenge_id, task_id, flag) — 提交FLAG
8. get_target_vm_list(race_id) — 查看已开启靶机
9. destroy_target_vm(vm_id) — 销毁靶机
10. renew_target_vm(vm_id) — 续期靶机
""",
        "成绩": """
【查看成绩流程】
1. verify_token(token) — 首次使用必须先登录
2. 练习场成绩：get_practice_score_leaderboard()
3. 赛事成绩：需要先 get_race_list() 获取race_id
   - get_race_overall_leaderboard(race_id) — 总排行
   - get_race_score_leaderboard(race_id) — 积分排行
   - get_theoretical_result(record_id) — 理论考试成绩
""",
    }

    for key, guide in guides.items():
        if key in intent:
            return guide

    return """
【通用操作流程】
1. verify_token(token) — 首次使用必须先登录
2. 根据需求选择模块：
   - 练习场：get_practice_challenges() 浏览题目
   - 赛事：get_race_list() 获取赛事列表
   - 签到：sign_in()
   - 排行榜：get_practice_score_leaderboard() 或赛事排行
3. 如需更详细的流程指引，请用更具体的意图再次调用，如：做题、比赛、报名、理论考试、靶场、签到、排行榜、成绩
"""


# ============================================================
# 第二部分：基础工具（无需登录或登录相关）
# ============================================================

@mcp.tool(description="【基础】获取青少年CTF服务器的当前日期及时间。用于判断赛事是否在有效期内等场景。")
def get_current_time() -> str:
    logger.info("正在获取当前时间")
    now = datetime.now()
    return f"""当前日期：{now.strftime('%Y-%m-%d')}
当前时间：{now.strftime('%H:%M:%S')}
ISO格式：{now.isoformat()}
时间戳：{now.timestamp()}"""


@mcp.tool(description="【基础】获取青少年CTF平台的基本信息（网站名称、版权、备案号等）。无需登录。")
def get_platform_info() -> str:
    logger.info("正在获取平台信息")
    return qsnctf_platform.get_platform_settings()


@mcp.tool(description="【登录】验证Bearer Token并登录青少年CTF平台，同时获取个人信息。这是使用大部分功能的前提，必须最先调用。")
def verify_token(token: str) -> str:
    """
    验证Bearer Token并登录。

    参数:
        token: Bearer Token（从青少年CTF网站获取）

    返回:
        验证结果和个人信息。成功后即可调用其他需要登录的工具。
    """
    logger.info("正在验证Bearer Token")
    global qsnctf_handle
    qsnctf_handle = qsnctf_platform.PlatformExecute(token)
    result = qsnctf_handle.verify_token()
    if "无效" in result or "过期" in result:
        return result + "\n\n请检查Token是否正确，可从青少年CTF网站的浏览器开发者工具中获取Bearer Token。"
    return result + "\n\n登录成功！现在可以使用练习场和赛事相关功能了。"


# ============================================================
# 第三部分：用户日常操作（签到、通知等）
# ============================================================


@mcp.tool(description="【日常】执行每日签到，可获得金币奖励。前置条件：verify_token。")
def sign_in() -> str:
    logger.info("正在签到")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.sign_in_platform()


@mcp.tool(description="【日常】获取平台首页通知列表。前置条件：verify_token。")
def get_index_notice(page: int = 1, page_size: int = 6) -> str:
    """
    获取首页通知列表。

    参数:
        page: 页码，默认1
        page_size: 每页数量，默认6
    """
    logger.info("正在获取首页通知列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_index_notice(page=page, page_size=page_size)


@mcp.tool(description="【日常】获取热门题目标签，了解当前热门方向。前置条件：verify_token。")
def get_popular_challenge_tags() -> str:
    logger.info("正在获取热门题目标签")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_popular_challenge_tags()


# ============================================================
# 第四部分：练习场（Practice）— 日常练习区域，race_id固定为5
# 练习场特点：个人练习、无时间限制、只有CTF解题题型
# ============================================================

@mcp.tool(description="【练习场】获取练习场的题目分类（Web、Crypto、Reverse等），返回分类ID和名称。前置条件：verify_token。建议在做题前先调用此工具了解有哪些分类。")
def get_practice_challenge_types() -> str:
    logger.info("正在获取练习场题目类型")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_practice_challenge_types(race_id=PRACTICE_RACE_ID)


@mcp.tool(description="【练习场】获取练习场题目列表，支持按分类、难度、关键词筛选。前置条件：verify_token。如果用户只给了题目名称，用keyword参数搜索获取题目ID。")
def get_practice_challenges(category_id: int = None, difficulty: int = None, keyword: str = None, user_answer: bool = None, user_favorite: bool = None, tag_ids: str = None) -> str:
    """
    获取练习场题目列表。

    参数:
        category_id: 题目分类ID（可选），从 get_practice_challenge_types 获取
        difficulty: 难度等级1-10（可选），数字越大越难
        keyword: 搜索关键词/题目名称（可选），用于按名称搜索题目
        user_answer: 是否已解答（可选），true=已解答, false=未解答
        user_favorite: 是否收藏（可选），true=已收藏, false=未收藏
        tag_ids: 标签ID列表，逗号分隔（可选），从 get_popular_challenge_tags 获取
    """
    logger.info("正在获取练习场题目列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_practice_challenges(
        category_id=category_id,
        difficulty=difficulty,
        keyword=keyword,
        user_answer=user_answer,
        user_favorite=user_favorite,
        tag_ids=tag_ids
    )


@mcp.tool(description="【练习场】提交练习场题目的FLAG。前置条件：verify_token。需要先从 get_practice_challenges 获取题目ID。FLAG格式通常为 flag{...} 或 qsnctf{...}。")
def submit_practice_flag(challenge_id: int, flag: str) -> str:
    """
    提交练习场题目FLAG。

    参数:
        challenge_id: 题目ID（必填），从 get_practice_challenges 获取
        flag: 提交的FLAG字符串（必填），通常格式为 flag{...} 或 qsnctf{...}
    """
    logger.info("正在提交练习场题目FLAG")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.submit_flag(challenge_id, id=PRACTICE_RACE_ID, flag=flag)


@mcp.tool(description="【练习场】启动练习场题目的Docker容器，获取访问URL。前置条件：verify_token。仅Web/Pwn等需要环境的题目才需启动容器。如果用户只给了题目名称，先搜索获取题目ID。")
def issue_practice_container(challenge_id: int) -> str:
    """
    启动练习场题目的Docker容器。

    参数:
        challenge_id: 题目ID（必填），从 get_practice_challenges 获取
    """
    logger.info("正在启动练习场题目容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.start_container(challenge_id, id=PRACTICE_RACE_ID)


@mcp.tool(description="【练习场】获取练习场已开启的容器列表。前置条件：verify_token。用于查看当前正在运行的容器及其URL。")
def get_practice_container_list() -> str:
    logger.info("正在获取练习场已开启的容器列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_container_list(id=PRACTICE_RACE_ID)


@mcp.tool(description="【练习场】删除练习场已开启的容器。前置条件：verify_token。容器ID从 get_practice_container_list 获取。容器1小时后自动过期，也可手动删除。")
def del_practice_container(container_id: str) -> str:
    """
    删除练习场已开启的容器。

    参数:
        container_id: 容器ID（必填），从 get_practice_container_list 获取
    """
    logger.info("正在删除练习场容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.del_container(container_id)

@mcp.tool(description="【练习场】续期练习场已开启的容器。前置条件：verify_token。容器ID从 get_practice_container_list 获取。")
def renew_practice_container(container_id: str) -> str:
    """
    续期练习场已开启的容器。

    参数:
        container_id: 容器ID（必填），从 get_practice_container_list 获取
    """
    logger.info("正在续期练习场容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.renew_container(container_id)

@mcp.tool(description="【练习场】获取练习场解题动态，查看其他用户的解题记录。前置条件：verify_token。")
def get_practice_dynamic(page: int = 1, page_size: int = 20) -> str:
    """
    获取练习场解题动态。

    参数:
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取练习场解题动态")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_dynamic(id=PRACTICE_RACE_ID, page=page, page_size=page_size)


@mcp.tool(description="【练习场】获取练习场积分排行榜。前置条件：verify_token。")
def get_practice_score_leaderboard(page: int = 1, page_size: int = 20) -> str:
    """
    获取练习场积分排行榜。

    参数:
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取练习场排行榜")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_score_leaderboard(id=PRACTICE_RACE_ID, page=page, page_size=page_size)


@mcp.tool(description="【练习场】获取练习场金币记录。前置条件：verify_token。解题可获得金币奖励。")
def get_practice_gold_coins(page: int = 1, page_size: int = 20) -> str:
    """
    获取练习场金币记录。

    参数:
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取练习场金币列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_gold_coin_summary(id=PRACTICE_RACE_ID, page=page, page_size=page_size)


# ============================================================
# 第五部分：赛事（Race）— 限时竞赛区域
# 赛事特点：团队参赛、有时间限制、可能包含CTF/理论/靶场三种题型
# 所有赛事工具都需要 race_id，从 get_race_list 获取
# ============================================================

@mcp.tool(description="【赛事】获取赛事标签/分类列表。前置条件：verify_token。用于了解平台有哪些类型的赛事。")
def get_race_tags() -> str:
    logger.info("正在获取赛事标签")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_tags()


@mcp.tool(description="【赛事】获取所有赛事列表，包含赛事ID、名称、时间、状态等。前置条件：verify_token。这是参与赛事的第一步，所有赛事操作都需要从此获取race_id。")
def get_race_list() -> str:
    logger.info("正在获取赛事列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_raceaces()


@mcp.tool(description="【赛事】获取赛事团队信息。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_race_team_info(race_id: int) -> str:
    """
    获取赛事团队信息。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事团队信息")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_team_info(race_id)


@mcp.tool(description="【赛事】获取赛事重要通知。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_race_important_notice(race_id: int) -> str:
    """
    获取赛事重要通知。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事重要通知")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_important_notice(race_id)


@mcp.tool(description="【赛事】获取赛事公告列表。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_race_notice(race_id: int, page: int = 1, page_size: int = 10) -> str:
    """
    获取赛事公告列表。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认10
    """
    logger.info("正在获取赛事公告")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_notice(race_id, page, page_size)


@mcp.tool(description="【赛事】报名参加个人赛。前置条件：verify_token。需要先从 get_race_list 获取race_id。仅个人赛(mode=1)可使用此接口报名。")
def join_individual_competition(race_id: int) -> str:
    """
    报名参加个人赛。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在报名个人赛")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.individual_competition(race_id)


@mcp.tool(description="【赛事】取消赛事报名。前置条件：verify_token。需要先从 get_race_list 获取race_id。已报名的赛事（个人赛或团队赛）均可取消，取消后无法参赛。")
def cancel_individual_competition(race_id: int) -> str:
    """
    取消赛事报名。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在取消赛事报名")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.cancel_individual_competition(race_id)


# ============================================================
# 第六部分：赛事CTF解题
# ============================================================

@mcp.tool(description="【赛事·CTF解题】获取赛事中CTF题目的分类（Web、Crypto等）。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_race_challenge_types(race_id: int) -> str:
    """
    获取赛事CTF题目分类。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事CTF题目类型")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_practice_challenge_types(race_id)


@mcp.tool(description="【赛事·CTF解题】获取赛事中的CTF题目列表，包含题目ID、名称、描述、难度、附件等。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_race_ctf_challenges(race_id: int) -> str:
    """
    获取赛事中CTF题目列表。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事CTF题目")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_ctf_challenge(race_id)


@mcp.tool(description="【赛事·CTF解题】提交赛事中CTF题目的FLAG。前置条件：verify_token。需要先从 get_race_ctf_challenges 获取题目ID，从 get_race_list 获取赛事ID。")
def submit_race_flag(challenge_id: int, flag: str, race_id: int) -> str:
    """
    提交赛事中CTF题目FLAG。

    参数:
        challenge_id: 题目ID（必填），从 get_race_ctf_challenges 获取
        flag: 提交的FLAG字符串（必填）
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在提交赛事CTF题目FLAG")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.submit_flag(challenge_id, id=race_id, flag=flag)


@mcp.tool(description="【赛事·CTF解题】启动赛事CTF题目的Docker容器，获取访问URL。前置条件：verify_token。仅Web/Pwn等需要环境的题目才需启动。")
def issue_race_container(challenge_id: int, race_id: int) -> str:
    """
    启动赛事CTF题目的Docker容器。

    参数:
        challenge_id: 题目ID（必填），从 get_race_ctf_challenges 获取
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在启动赛事CTF题目容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.start_container(challenge_id, id=race_id)


@mcp.tool(description="【赛事·CTF解题】获取赛事已开启的容器列表。前置条件：verify_token。用于查看当前正在运行的容器及其URL。")
def get_race_container_list(race_id: int) -> str:
    logger.info("正在获取赛事已开启的容器列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_container_list(id=race_id)


@mcp.tool(description="【赛事】删除赛事已开启的容器。前置条件：verify_token。容器ID从 get_race_container_list 获取。容器1小时后自动过期，也可手动删除。")
def del_race_container(race_id: int, container_id: str) -> str:
    """
    删除赛事已开启的容器。

    参数:
        container_id: 容器ID（必填），从 get_race_container_list 获取
    """
    logger.info("正在删除赛事容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.del_container(container_id=container_id)

@mcp.tool(description="【赛事】续期赛事已开启的容器。前置条件：verify_token。容器ID从 get_race_container_list 获取。")
def renew_race_container(race_id: int, container_id: str) -> str:
    """
    续期赛事已开启的容器。

    参数:
        container_id: 容器ID（必填），从 get_race_container_list 获取
    """
    logger.info("正在续期赛事容器")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.renew_container(container_id=container_id)


@mcp.tool(description="【赛事·CTF解题】获取赛事CTF解题动态，查看各队伍的解题记录。前置条件：verify_token。")
def get_race_ctf_dynamic(race_id: int) -> str:
    """
    获取赛事CTF解题动态。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事CTF解题动态")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_team_ctf_dynamic(race_id)


# ============================================================
# 第七部分：赛事理论考试
# ============================================================

@mcp.tool(description="【赛事·理论考试】获取赛事理论考试信息（考试时间、题数、时限、总分等）。前置条件：verify_token。在开始考试前务必先查看此信息。")
def get_race_theoretical_info(race_id: int) -> str:
    """
    获取赛事理论考试信息。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事理论考试信息")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_theoretical_info(race_id)


@mcp.tool(description="【赛事·理论考试】获取赛事理论试卷信息。前置条件：verify_token。")
def get_race_theoretical_paper(race_id: int) -> str:
    """
    获取赛事理论试卷信息。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事理论试卷信息")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_race_theoretical_paper(race_id)


@mcp.tool(description="【赛事·理论考试】开始理论考试，返回record_id用于后续提交答案。前置条件：verify_token。注意：开始后计时，请确认已准备好再调用。")
def start_theoretical_exam(race_id: int) -> str:
    """
    开始理论考试。开始后计时，请确认已准备好。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取

    返回:
        包含record_id，后续提交答案需要此ID
    """
    logger.info("正在开始理论考试")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.start_theoretical_exam(race_id)


@mcp.tool(description="【赛事·理论考试】获取理论考试题目列表，包含题目、选项、分值等。前置条件：verify_token。需要先 start_theoretical_exam 开始考试。")
def get_theoretical_questions(race_id: int) -> str:
    """
    获取理论考试题目。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取理论考试题目")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_theoretical_questions(race_id)


@mcp.tool(description="【赛事·理论考试】提交理论考试单题答案。前置条件：verify_token。需要先从 start_theoretical_exam 获取record_id，从 get_theoretical_questions 获取question_id和choice_ids。")
def submit_theoretical_answer(race_id: int, record_id: int, question_id: int, choice_ids: list) -> str:
    """
    提交理论考试答案。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        record_id: 考试记录ID（必填），从 start_theoretical_exam 返回结果获取
        question_id: 题目ID（必填），从 get_theoretical_questions 获取
        choice_ids: 选择的选项ID列表（必填），从 get_theoretical_questions 获取选项ID
    """
    logger.info("正在提交理论考试答案")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.submit_theoretical_answer(race_id, record_id, question_id, choice_ids)


@mcp.tool(description="【赛事·理论考试】获取理论考试成绩。前置条件：verify_token。需要先从 start_theoretical_exam 获取record_id。")
def get_theoretical_result(record_id: int) -> str:
    """
    获取理论考试成绩。

    参数:
        record_id: 考试记录ID（必填），从 start_theoretical_exam 返回结果获取
    """
    logger.info("正在获取理论考试成绩")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_theoretical_result(record_id)


@mcp.tool(description="【赛事·理论考试】获取赛事理论成绩信息。前置条件：verify_token。")
def get_team_theoretical(race_id: int) -> str:
    """
    获取赛事理论成绩。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事理论成绩")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_team_theoretical(race_id)


# ============================================================
# 第八部分：赛事靶场（Target）— 攻防靶机模式
# 靶场题目包含多个任务(Task)，每个任务可独立提交FLAG或校验
# ============================================================

@mcp.tool(description="【赛事·靶场】获取赛事靶场题目分类。前置条件：verify_token。需要先从 get_race_list 获取race_id。")
def get_target_challenge_types(race_id: int) -> str:
    """
    获取赛事靶场题目分类。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事靶场题目类型")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_challenge_types(race_id)


@mcp.tool(description="【赛事·靶场】获取赛事靶场团队信息（排名、得分、解题数等）。前置条件：verify_token。")
def get_target_team_info(race_id: int) -> str:
    """
    获取赛事靶场团队信息。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取赛事靶场团队信息")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_team_info(race_id)


@mcp.tool(description="【赛事·靶场】获取赛事靶场题目列表，包含题目ID、名称、难度、任务列表等。前置条件：verify_token。靶场题目包含多个任务(Task)，每个任务有独立的FLAG。")
def get_target_challenges(race_id: int, page: int = 1, page_size: int = 8) -> str:
    """
    获取赛事靶场题目列表。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认8
    """
    logger.info("正在获取赛事靶场题目")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_challenges(race_id, page, page_size)


@mcp.tool(description="【赛事·靶场】启动靶场题目的靶机，获取访问地址。前置条件：verify_token。启动后可远程连接靶机进行攻防操作。")
def start_target_vm(race_id: int, challenge_id: int) -> str:
    """
    启动靶场靶机。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        challenge_id: 题目ID（必填），从 get_target_challenges 获取
    """
    logger.info("正在启动靶场靶机")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.start_target_vm(race_id, challenge_id)


@mcp.tool(description="【赛事·靶场】获取靶场题目的任务详情，包含每个任务的ID、名称、描述、分值、状态。前置条件：verify_token。")
def get_target_detail(race_id: int, challenge_id: int) -> str:
    """
    获取靶场题目任务详情。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        challenge_id: 题目ID（必填），从 get_target_challenges 获取
    """
    logger.info("正在获取靶场题目详情")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_detail(race_id, challenge_id)


@mcp.tool(description="【赛事·靶场】校验靶场任务完成情况（脚本检测类任务）。前置条件：verify_token。需要先启动靶机获取vm_id。")
def check_target_task(race_id: int, challenge_id: int, task_id: int, vm_id: int) -> str:
    """
    校验靶场任务完成情况。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        challenge_id: 题目ID（必填），从 get_target_challenges 获取
        task_id: 任务ID（必填），从 get_target_detail 获取
        vm_id: 靶机ID（必填），从 start_target_vm 返回结果或 get_target_vm_list 获取
    """
    logger.info("正在校验靶场任务")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.check_target_task(race_id, challenge_id, task_id, vm_id)


@mcp.tool(description="【赛事·靶场】提交靶场任务的FLAG（Flag类任务）。前置条件：verify_token。需要先从 get_target_detail 获取task_id。")
def submit_target_flag(race_id: int, challenge_id: int, task_id: int, flag: str) -> str:
    """
    提交靶场任务FLAG。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        challenge_id: 题目ID（必填），从 get_target_challenges 获取
        task_id: 任务ID（必填），从 get_target_detail 获取
        flag: FLAG字符串（必填）
    """
    logger.info("正在提交靶场任务FLAG")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.submit_target_flag(race_id, challenge_id, task_id, flag)


@mcp.tool(description="【赛事·靶场】获取赛事中已开启的靶机列表，包含访问地址、状态、过期时间等。前置条件：verify_token。")
def get_target_vm_list(race_id: int) -> str:
    """
    获取已开启的靶机列表。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
    """
    logger.info("正在获取靶机列表")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_vm_list(race_id)


@mcp.tool(description="【赛事·靶场】销毁已开启的靶机。前置条件：verify_token。vm_id从 get_target_vm_list 获取。")
def destroy_target_vm(vm_id: int) -> str:
    """
    销毁靶机。

    参数:
        vm_id: 靶机ID（必填），从 get_target_vm_list 获取
    """
    logger.info("正在销毁靶机")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.destroy_target_vm(vm_id)


@mcp.tool(description="【赛事·靶场】续期靶机（延长使用时间）。前置条件：verify_token。vm_id从 get_target_vm_list 获取。")
def renew_target_vm(vm_id: int) -> str:
    """
    续期靶机。

    参数:
        vm_id: 靶机ID（必填），从 get_target_vm_list 获取
    """
    logger.info("正在续期靶机")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.renew_target_vm(vm_id)


# ============================================================
# 第九部分：赛事排行榜
# ============================================================

@mcp.tool(description="【赛事·排行榜】获取赛事解题榜单，展示各队解题情况和一血/二血/三血标记。前置条件：verify_token。")
def get_race_solving_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事解题榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事解题榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_solving_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事题目榜单，展示每道题的解出次数和分值。前置条件：verify_token。")
def get_race_question_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事题目榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事题目榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_question_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事积分榜单。前置条件：verify_token。")
def get_race_score_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事积分榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事积分榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_score_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事个人榜单。前置条件：verify_token。")
def get_race_individual_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事个人榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事个人榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_individual_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事理论考试榜单。前置条件：verify_token。")
def get_race_theory_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事理论考试榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事理论榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_theory_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事靶场榜单。前置条件：verify_token。")
def get_race_target_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事靶场榜单。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事靶场榜单")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_target_leaderboard(race_id, page, page_size)


@mcp.tool(description="【赛事·排行榜】获取赛事总榜（综合CTF+理论+靶场的总排名）。前置条件：verify_token。")
def get_race_overall_leaderboard(race_id: int, page: int = 1, page_size: int = 20) -> str:
    """
    获取赛事总榜。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    logger.info("正在获取赛事总榜")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_overall_leaderboard(race_id, page, page_size)


# ============================================================
# 第十部分：赛事管理（反作弊等）
# ============================================================

@mcp.tool(description="【赛事·管理】获取赛事反作弊监控预警数据。前置条件：verify_token。仅赛事组织者/管理员使用。")
def get_repeat_user(race_id: int, page: int = 1, page_size: int = 15) -> str:
    """
    获取反作弊监控预警。

    参数:
        race_id: 赛事ID（必填），从 get_race_list 获取
        page: 页码，默认1
        page_size: 每页数量，默认15
    """
    logger.info("正在获取反作弊监控")
    global qsnctf_handle
    if qsnctf_handle is None:
        return "请先调用 verify_token 进行登录"
    return qsnctf_handle.get_repeat_user(race_id, page, page_size)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
