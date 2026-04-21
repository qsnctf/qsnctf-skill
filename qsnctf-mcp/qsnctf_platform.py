# 平台功能接口
import requests
from typing import Dict, Any, Optional
from dataclasses import dataclass

# 全局变量
PLATFORM_API_URL = "https://www.qsnctf.com/"

# 不需要登录的接口
def get_platform_settings():
    """
    获取平台设置信息。

    返回:
        PlatformSettings: 平台设置信息对象

    异常:
        requests.RequestException: 当请求失败时抛出异常
    """
    response = requests.get(PLATFORM_API_URL + "api/settings")
    response.raise_for_status()

    data = response.json()
    results = data.get("results", [])
    try:
        result = {}
        target_keys = ['WEBSITE_NAME', 'WEBSITE_COPYRIGHT', 'WEBSITE_RECORD']
        
        for item in results:
            if item['key'] in target_keys:
                result[item['key']] = item['_value']
        return f"""网站名称：{result['WEBSITE_NAME']}
版权信息：{result['WEBSITE_COPYRIGHT']}
网站备案：{result['WEBSITE_RECORD']}"""
    except requests.RequestException as e:
        return f"获取失败：{str(e)}"

# 需要登录的接口
class PlatformExecute:
    """
    平台执行接口。
    """
    def __init__(self, token: str):
        self.token = token

    def _format_user_info(self, data: dict) -> str:
        def safe(value, default="未填写"):
            return value if value not in [None, "", []] else default

        def gender_map(g):
            return {1: "男", 2: "女"}.get(g, "未知")

        def bool_map(v, true_text="是", false_text="否"):
            return true_text if v else false_text

        def verify_map(v):
            return "已验证" if v else "未验证"

        def id_verify_map(v):
            return "已认证" if v else "未认证"

        return f"""
用户 ID: {safe(data.get('id'))}
用户名：{safe(data.get('username'))}
性别：{gender_map(data.get('gender'))}
手机号：{safe(data.get('phone'))}
邮箱：{safe(data.get('email'))}
所属组织：{safe(data.get('affiliation'))}
个人介绍：{safe(data.get('introduction'))}
隐藏状态：{bool_map(data.get('is_hidden'), "是", "否")}
邮箱验证：{verify_map(data.get('is_email_verified'))}
手机验证：{verify_map(data.get('is_phone_verified'))}
实名认证：{id_verify_map(data.get('is_id_card_verified'))}
地区：{safe(data.get('district'))}
生日：{safe(data.get('birthday'))}
学历：{safe(data.get('education'))}
头像 URL: {safe(data.get('avatar_url'), "未设置")}
金币数量：{safe(data.get('gold_coins'), 0)}
积分数量：{safe(data.get('points_numbers'), 0)}
""".strip()
    
    def verify_token(self):
        """
        验证Bearer Token。
        """
        response = requests.get(PLATFORM_API_URL + "api/profile", headers={"Authorization": f"Bearer {self.token}"})
        if response.status_code != 200:
            if response.status_code == 401:
                return "Token 无效或已过期"
            else:
                return f"验证失败：{response.status_code}"
        response.raise_for_status()
        return self._format_user_info(response.json())
    
    def sign_in_platform(self):
        """
        签到。
        """
        response = requests.post(PLATFORM_API_URL + "/api/api/sign_in", headers={"Authorization": f"Bearer {self.token}"})
        if response.status_code != 200:
            if response.status_code == 401:
                return "Token 无效或已过期"
            else:
                return f"签到失败：{response.status_code}"
        response.raise_for_status()
        return "签到成功"

    def get_popular_challenge_tags(self):
        """
        获取热门题目标签（手动分页）
        """
        headers = {"Authorization": f"Bearer {self.token}"}

        page = 1
        all_results = []

        while True:
            response = requests.get(f"{PLATFORM_API_URL}/api/api/challenge_tags?page={page}", headers=headers)

            if response.status_code != 200:
                if response.status_code == 401:
                    return "Token 无效或已过期"
            data = response.json()
            results = data.get("results", [])

   
            if not results:
                break

            all_results.extend(results)

            page += 1

        if not all_results:
            return "暂无热门题目标签"


        return "\n".join(
            f"ID：{tag['id']}，名称：{tag['name']}，数量：{tag['count']}题"
            for tag in all_results
        )
    
    def get_practice_challenge_types(self, race_id: int):
        """
        获取练习场题目类型。
        """
        headers = {"Authorization": f"Bearer {self.token}"}

        response = requests.get(f"{PLATFORM_API_URL}/api/api/races/{race_id}/ctf/category", headers=headers)

        if response.status_code != 200:
            if response.status_code == 401:
                return "Token 无效或已过期"
        data = response.json()
        results = data.get("results", [])

        if not results:
            return "暂无练习场题目类型"

        return "\n".join(
            f"ID：{category['id']}，名称：{category['name']}， 已解答：{category['answer_count']}题, 共{category['count']}题"
            for category in results
        )
    
    def get_practice_challenges(self, category_id: int = None, difficulty: int = None, keyword: str = None, user_answer: bool = None, user_favorite: bool = None, tag_ids: str = None):
        """
        获取练习场题目。
        参数:
            category_id: 题目分类ID （可选）
            difficulty: 难度等级 1-10 （可选）
            keyword: 搜索关键词（标题） （可选）
            user_answer: 是否已解答 （可选） true: 已解答, false: 未解答
            user_favorite: 是否收藏题目 （可选） true: 收藏, false: 不收藏
            tag_ids: 题目目标签ID列表（逗号分隔） （可选）

        """
        headers = {"Authorization": f"Bearer {self.token}"}

        params = {}
        if category_id is not None:
            params["category"] = category_id
        if difficulty is not None:
            params["difficulty"] = difficulty
        if keyword is not None:
            params["keyword"] = keyword
        if user_answer is not None:
            params["user_answer"] = str(user_answer).lower()
        if user_favorite is not None:
            params["user_favorite"] = str(user_favorite).lower()
        if tag_ids is not None:
            params["tag_ids"] = tag_ids

        params["page"] = 1
        params["page_size"] = 500

        response = requests.get(
            f"{PLATFORM_API_URL}/api/api/races/5/ctf/challenge",
            headers=headers,
            params=params
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data = response.json()
        total = data.get("count", 0)
        results = data.get("results", [])

        if not results:
            return "暂无练习场题目"

        def format_challenge(challenge):
            cid = challenge.get("id", "")
            question = challenge.get("question", "未知")
            diff = challenge.get("difficulty", 0)
            desc = challenge.get("description", "")
            file_list = challenge.get("file_list", [])
            answer_count = challenge.get("answer_count", 0)
            score = challenge.get("score", 0)
            hints = challenge.get("hints", [])
            ranking = challenge.get("ranking", [])
            status = challenge.get("status", False)
            image = challenge.get("image")
            is_static_score = challenge.get("is_static_score", False)
            tag = challenge.get("tag", [])
            favorite_count = challenge.get("favorite_count", 0)
            is_favorite = challenge.get("is_favorite", False)
            env_type = challenge.get("env_type", 0)

            files_str = ""
            if file_list:
                file_items = []
                for f in file_list:
                    file_items.append(f"{f.get('file_name', '未知')} ({f.get('file_url', '')})")
                files_str = "\n    ".join(file_items)
            else:
                files_str = "无"

            hints_str = "、".join(str(h) for h in hints) if hints else "无"

            ranking_str = ""
            if ranking:
                rank_items = []
                for r in ranking:
                    rank_items.append(f"{r.get('name', '未知')}（ID: {r.get('id', '')}）")
                ranking_str = "、".join(rank_items)
            else:
                ranking_str = "无"

            tags_str = "、".join(t.get("name", "") for t in tag) if tag else "无"

            lines = [
                f"题目 ID: {cid}",
                f"题目名称：{question}",
                f"难度等级：{diff}",
                f"题目描述：{desc}",
                f"附件文件：{files_str}",
                f"解答人数：{answer_count}",
                f"题目分数：{score}",
                f"题目提示：{hints_str}",
                f"解题排名（前三）：{ranking_str}",
                f"是否已解答：{"是" if status else "否"}",
                f"动态容器镜像：{image or '无'}",
                f"静态分数：{"是" if is_static_score else "否"}",
                f"题目标签：{tags_str}",
                f"收藏人数：{favorite_count}",
                f"是否已收藏：{"是" if is_favorite else "否"}",
                f"环境类型：{env_type}",
            ]
            return "\n".join(lines)

        challenge_outputs = []
        for idx, challenge in enumerate(results, 1):
            challenge_outputs.append(f"--- 第 {idx} 题 ---\n{format_challenge(challenge)}")

        header = f"共 {total} 道题目，当前返回 {len(results)} 道：\n"
        return header + "\n\n".join(challenge_outputs)

    def submit_flag(self, challenge_id: int, id: int, flag: str) -> str:
        """
        提交练习场题目FLAG。

        参数:
            challenge_id: 练习场题目ID
            id: 提交的试卷ID，赛事可指定，练习场为固定值5
            flag: 提交的FLAG
        返回:
            提交结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}

        data = {
            "challenge_id": challenge_id,
            "flag": flag,
            "id": id
        }

        response = requests.post(
            f"{PLATFORM_API_URL}api/api/races/{id}/challenge/{challenge_id}/flag",
            headers=headers,
            json=data
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data = response.json()
        # 如果 detail 存在，内容等于 回答错误 ，则返回错误信息
        if data.get("detail") == "回答错误":
            return "提交失败：回答错误"
        return data.get("message", "提交成功")
   
   # 下发Docker容器 
   # https://www.qsnctf.com/api/api/races/5/challenge/10/docker
    def start_container(self, challenge_id: int, id: int) -> str:
        """
        下发Docker容器。

        参数:
            challenge_id: 练习场题目ID
            id: 提交的试卷ID，赛事可指定，练习场为固定值5
        返回:
            下发结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.post(f"{PLATFORM_API_URL}api/api/races/{id}/challenge/{challenge_id}/docker", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code == 400:
            return "下发失败：参数错误，您可能已经启动过该容器。"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data = response.json()
        # 如果 detail 存在，则返回错误信息
        if data.get("detail"):
            return data.get("detail")

        if "container_id" not in data:
            return "下发失败：容器ID不存在"
        docker_urls = data.get('docker_url', [])
        if isinstance(docker_urls, list):
            urls_str = "、".join(f"容器URL{i+1}：{url}" for i, url in enumerate(docker_urls)) if docker_urls else "无"
        else:
            urls_str = f"容器URL：{docker_urls}" if docker_urls else "无"
        return f"下发成功，容器ID：{data.get('container_id', '')}，{urls_str}，过期时间：1小时"

    # 获取容器列表 
    # https://www.qsnctf.com/api/api/races/5/container
    def get_container_list(self, id: int) -> str:
        """
        获取容器列表。

        参数:
            id: 提交的试卷ID，赛事可指定，练习场为固定值5
        返回:
            容器列表信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{PLATFORM_API_URL}api/api/races/{id}/container", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data = response.json()
        # 如果 detail 存在，则返回错误信息
        if data.get("detail"):
            return data.get("detail")
        if "count" not in data:
            return "获取失败：容器列表不存在"
        return f"获取成功，共 {data.get('count', 0)} 个容器, 容器列表：{data.get('results', [])}"

    def del_container(self, container_id: str) -> str:
        """
        删除容器。

        参数:
            container_id: 容器ID
        返回:
            删除结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.delete(f"{PLATFORM_API_URL}api/api/docker/{container_id}", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"
        if "detail" in response.json():
            return response.json().get("detail")
        else:
            return response.json()


    def renew_container(self, container_id: str) -> str:
        """
        续期容器。

        参数:
            container_id: 容器ID
        返回:
            续期结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.put(f"{PLATFORM_API_URL}api/api/docker/{container_id}", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"
        if "detail" in response.json():
            return response.json().get("detail")
        else:
            return response.json()
    
    # https://www.qsnctf.com/api/api/races/5/dynamic?page=1&page_size=20
    def get_dynamic(self, id: int, page: int = 1, page_size: int = 20) -> str:
        """
        获取动态列表。

        参数:
            id: 提交的试卷ID，赛事可指定，练习场为固定值5
            page: 页码，默认1
            page_size: 每页数量，默认20
        返回:
            动态列表信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{PLATFORM_API_URL}api/api/races/{id}/dynamic?page={page}&page_size={page_size}", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"
        if "detail" in response.json():
            return response.json().get("detail")
        else:
            if response.json().get("count") > 0:
                data = response.json().get("results")
                result_str = ""

                for item in data:
                    result_str += f"{item['create_time']} | {item['team_name']} | {item['ctf_challenge']} | {item['message']}\n"
                return result_str
            else:
                return "获取失败：动态列表不存在"
    
    # https://www.qsnctf.com/api/api/index_notice?page=1&page_size=6
    def get_index_notice(self, page: int = 1, page_size: int = 6) -> str:
        """
        获取首页通知列表。

        参数:
            page: 页码，默认1
            page_size: 每页数量，默认6
        返回:
            首页通知列表信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{PLATFORM_API_URL}api/api/index_notice?page={page}&page_size={page_size}", headers=headers)
        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"
        if "detail" in response.json():
            return response.json().get("detail")
        else:
            if response.json().get("count") > 0:
                data = response.json().get("results")

                result_str = ""

                for item in data:
                    result_str += (
                        f"时间：{item['create_time']}\n"
                        f"标题：{item['title']}\n"
                        f"内容：{item['content']}\n"
                        f"{'-'*30}\n"
                    )

                return result_str
            else:
                return "获取失败：首页通知列表不存在"
    # https://www.qsnctf.com/api/api/races/5/score_leaderboard?page=1&page_size=20
    def get_score_leaderboard(self, id: int, page: int = 1, page_size: int = 20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{id}/score_leaderboard?page={page}&page_size={page_size}",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        if data_json.get("count", 0) > 0:
            data = data_json.get("results")

            result_str = ""

            for idx, item in enumerate(data, start=1):
                result_str += (
                    f"#{idx}\n"
                    f"用户：{item['name']}\n"
                    f"分数：{item['score']}\n"
                    f"解题数：{item['count']}\n"
                    f"分类：{item['category_name']}\n"
                    f"最后提交：{item['solve_time']}\n"
                    f"{'-'*30}\n"
                )

            return result_str

        return "获取失败：排行榜为空"

    # https://www.qsnctf.com/api/api/gold_coin_summary?page=1&page_size=20
    def get_gold_coin_summary(self, page: int = 1, page_size: int = 20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/gold_coin_summary?page={page}&page_size={page_size}",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        if data_json.get("count", 0) > 0:
            data = data_json.get("results")

            result_str = ""

            for idx, item in enumerate(data, start=1):
                aff = item.get("affiliation") or "无"

                result_str += (
                    f"#{idx}\n"
                    f"用户：{item.get('username')}\n"
                    f"组织：{aff}\n"
                    f"金币：{item.get('total_gold_coins')}\n"
                    f"获得：{item.get('total_gained')}\n"
                    f"消费：{item.get('total_spent')}\n"
                    f"{'-'*30}\n"
                )

            return result_str
    
    # https://www.qsnctf.com/api/api/tags 获取竞赛/赛事标签
    def get_race_tags(self) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{PLATFORM_API_URL}api/api/tags", headers=headers)

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        result_str = ""

        # 👉 赛事形式
        comp = data_json.get("competition_format", [])
        if comp:
            result_str += "【赛事形式】\n"
            for item in comp:
                result_str += f"{item['id']} | {item['name']}\n"
            result_str += "-" * 30 + "\n"

        # 👉 赛事标签
        tags = data_json.get("race_tag", [])
        if tags:
            result_str += "【赛事标签】\n"
            for item in tags:
                result_str += f"{item['id']} | {item['name']}\n"

        return result_str if result_str else "获取失败：标签为空"

    # https://www.qsnctf.com/api/api/races?page=1&page_size=6
    def get_raceaces(self, page: int = 1, page_size: int = 6) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races?page={page}&page_size={page_size}",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", [])
        if not data:
            return "暂无赛事"

        result = []

        for idx, item in enumerate(data, 1):
            # 👉 状态
            status_map = {0: "未开始", 1: "进行中", 2: "已结束"}
            status = status_map.get(item.get("status"), "未知")

            # 👉 报名状态
            enroll = "已报名" if item.get("is_enroll") else "未报名"

            # 👉 模式（个人 / 团队）
            mode_map = {0: "团队赛", 1: "个人赛"}
            mode = mode_map.get(item.get("mode"), "未知")

            # 👉 标签
            tags = ", ".join(t["name"] for t in item.get("tags_info", [])) or "无"

            # 👉 比赛场次（race_exams）
            exams = []
            for e in item.get("race_exams", []):
                exams.append(
                    f"{e['name']} ({e['start_time']} ~ {e['end_time']})"
                )
            exams_str = "\n  - ".join(exams) if exams else "无"

            result.append(
                f"""
    ==============================
    #{idx} | ID: {item.get('id')}
    名称：{item.get('title')}
    状态：{status}
    标签：{tags}

    👉 报名信息
    报名状态：{enroll}
    报名时间：{item.get('enroll_start_time')} ~ {item.get('enroll_end_time')}
    模式：{mode}
    最大人数：{item.get('max_team_member')}

    👉 比赛信息
    组织方：{item.get('organizing_institution') or '未知'}
    创建时间：{item.get('create_time')}

    👉 场次
    - {exams_str}

    👉 其他
    是否需要实名：{'是' if item.get('enroll_need_to_identification') else '否'}
    结束后显示排行榜：{'是' if item.get('display_scoreboard_after_end') else '否'}
    ==============================
    """.strip()
            )

        return "\n\n".join(result)

    # https://www.qsnctf.com/api/api/races/{race_id}/individual_competition
    def individual_competition(self, race_id: int) -> str:
        """
        个人赛报名。

        参数:
            race_id: 赛事ID
        返回:
            报名结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.post(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/individual_competition",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"报名失败：{response.status_code}"

        data = response.json()
        if "detail" in data:
            return f"报名失败：{data.get('detail')}"
        return data.get("message", "报名成功")

    # https://www.qsnctf.com/api/api/races/{race_id}/cancel_individual_competition
    def cancel_individual_competition(self, race_id: int) -> str:
        """
        取消个人赛报名。

        参数:
            race_id: 赛事ID
        返回:
            取消报名结果信息
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.delete(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/cancel_individual_competition",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"取消报名失败：{response.status_code}"

        data = response.json()
        if "detail" in data:
            return f"取消报名失败：{data.get('detail')}"
        return data.get("message", "取消报名成功")

    # https://www.qsnctf.com/api/api/races/141/team_info 获取竞赛/赛事团队信息
    def get_race_team_info(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/team_info",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results")
        if not data:
            return "暂无队伍信息"

        result_str = (
            f"队伍ID：{data.get('id')}\n"
            f"队伍名称：{data.get('name')}\n"
            f"总题数：{data.get('count')}\n"
            f"已解题数：{data.get('solves_count')}\n"
            f"总分：{data.get('score')}\n"
            f"当前排名：#{data.get('rank')}\n"
            f"最早解题数：{data.get('team_earliest_counts')}\n"
        )

        return result_str

    # https://www.qsnctf.com/api/api/races/141/theoretical_dynamic 获取竞赛/赛事理论动态信息
    def get_race_theoretical_dynamic(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/theoretical_dynamic",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", [])
        if not data:
            return "暂无理论动态信息"

        result_str = ""

        for idx, item in enumerate(data, 1):
            result_str += (
                f"#{idx}\n"
                f"队伍：{item.get('team_name')}\n"
                f"开始时间：{item.get('create_time')}\n"
                f"结束时间：{item.get('end_time')}\n"
                f"{'-'*30}\n"
            )

        return result_str
    # https://www.qsnctf.com/api/api/races/141/notice?type=1&is_important=true 获取竞赛/赛事重要通知信息
    def get_race_important_notice(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/notice?type=1&is_important=true",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", [])
        if not data:
            return "暂无重要通知信息"

        result_str = ""

        for idx, item in enumerate(data, 1):
            title = item.get("title") or "（无标题）"

            result_str += (
                f"#{idx}\n"
                f"ID：{item.get('id')}\n"
                f"标题：{title}\n"
                f"内容：{item.get('content')}\n"
                f"发布时间：{item.get('create_time')}\n"
                f"{'-'*30}\n"
            )

        return result_str

    def get_race_theoretical_info(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/theoretical_info",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", {})
        if not data:
            return "暂无理论试卷信息"

        # 状态转换
        score_method = {
            1: "按最高分计算",
            2: "按平均分计算"
        }.get(data.get("score_methodology"), "未知")

        review_status = "已阅卷" if data.get("is_review") else "未阅卷"
        answer_status = "已作答" if data.get("answer_status") else "未作答"
        undo_status = "允许" if data.get("can_undo_answers") else "不允许"

        result_str = (
            f"📄 理论试卷信息\n"
            f"{'-'*30}\n"
            f"名称：{data.get('name')}\n"
            f"开始时间：{data.get('start_time')}\n"
            f"结束时间：{data.get('end_time')}\n"
            f"\n"
            f"题目数量：{data.get('count')}\n"
            f"总分：{data.get('total_score')}\n"
            f"\n"
            f"答题时限：{data.get('answer_time_limit')} 分钟\n"
            f"最大尝试次数：{data.get('allow_able_answer_attempts')}\n"
            f"\n"
            f"计分方式：{score_method}\n"
            f"是否允许撤回：{undo_status}\n"
            f"\n"
            f"作答状态：{answer_status}\n"
            f"阅卷状态：{review_status}\n"
        )

        return result_str

    def get_team_theoretical(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/team_theoretical",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", {})
        if not data:
            return "暂无队伍理论成绩信息"

        # 处理 rank（可能为 null）
        rank = data.get("rank") if data.get("rank") is not None else "暂无排名"

        result_str = (
            f"👥 队伍理论成绩\n"
            f"{'-'*30}\n"
            f"队伍ID：{data.get('id')}\n"
            f"队伍名称：{data.get('name')}\n"
            f"\n"
            f"题目总数：{data.get('count')}\n"
            f"已完成：{data.get('solve_count')}\n"
            f"\n"
            f"最高得分：{data.get('max_score')}\n"
            f"当前排名：{rank}\n"
        )

        return result_str

    # https://www.qsnctf.com/api/api/races/141/dynamic?page=1&page_size=8&is_ctf=true
    def get_team_ctf_dynamic(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/dynamic?page=1&page_size=8&is_ctf=true",
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", [])
        if not data:
            return "暂无队伍动态信息"

        result_str = ""

        for idx, item in enumerate(data, 1):
            result_str += (
                f"#{idx}\n"
                f"队伍：{item.get('team_name')}\n"
                f"用户：{item.get('username')}\n"
                f"题目：{item.get('ctf_challenge')}\n"
                f"结果：{item.get('message')}\n"
                f"时间：{item.get('create_time')}\n"
                f"{'-'*30}\n"
            )
        return result_str
    
    # https://www.qsnctf.com/api/api/target/141/category
    def get_target_challenge_types(self, race_id: int) -> str:
        """
        获取靶场题目类型。
        """
        headers = {"Authorization": f"Bearer {self.token}"}

        response = requests.get(f"{PLATFORM_API_URL}/api/api/target/{race_id}/category", headers=headers)

        if response.status_code != 200:
            if response.status_code == 401:
                return "Token 无效或已过期"
            if response.status_code != 200:
                return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        data = data_json.get("results", [])
        if not data:
            return "暂无练习场题目类型信息"

        result_str = ""

        for item in data:
            result_str += (
                f"#{item.get('id')}\n"
                f"名称：{item.get('name')}\n"
                f"数量：{item.get('count')}\n"
                f"{'-'*30}\n"
            )
        return result_str
    # https://www.qsnctf.com/api/api/races/141/ctf/challenge?page=1&page_size=8&category=
    def get_race_ctf_challenge(self, race_id: int, category: str = None, page: int = 1, page_size: int = 8) -> str:
        """
        获取赛事中CTF题目（完整格式化版）
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(
            f"{PLATFORM_API_URL}api/api/races/{race_id}/ctf/challenge",
            params={
                "page": page,
                "page_size": page_size,
                "category": category or ""
            },
            headers=headers
        )

        if response.status_code == 401:
            return "Token 无效或已过期"
        if response.status_code != 200:
            return f"请求失败：{response.status_code}"

        data_json = response.json()

        if "detail" in data_json:
            return data_json.get("detail")

        results = data_json.get("results", [])
        if not results:
            return "暂无CTF题目"

        result_str = ""
        result_str += f"题目总数：{data_json.get('count')}\n"
        result_str += f"当前页：{page}\n"
        result_str += f"{'='*50}\n"

        for idx, item in enumerate(results, 1):
            # 基本信息
            result_str += f"#{idx}\n"
            result_str += f"题目ID：{item.get('id')}\n"
            result_str += f"题目名称：{item.get('question')}\n"
            result_str += f"难度：{item.get('difficulty')}\n"
            result_str += f"分值：{item.get('score')}\n"
            result_str += f"解出人数：{item.get('answer_count')}\n"

            # 状态
            result_str += f"是否已解：{'✅ 已解决' if item.get('status') else '❌ 未解决'}\n"
            result_str += f"是否收藏：{'⭐ 是' if item.get('is_favorite') else '否'}\n"
            result_str += f"收藏数：{item.get('favorite_count')}\n"

            # 评分模式
            result_str += f"计分方式：{'动态分' if not item.get('is_static_score') else '静态分'}\n"

            # 环境类型
            env_type = item.get("env_type")
            env_map = {
                1: "容器环境",
                2: "靶机环境",
                None: "无环境"
            }
            result_str += f"环境类型：{env_map.get(env_type, '未知')}\n"

            # 描述
            desc = item.get("description") or "（无描述）"
            result_str += f"题目描述：{desc}\n"

            # 文件
            files = item.get("file_list", [])
            if files:
                result_str += "附件：\n"
                for f in files:
                    result_str += f"  - {f.get('file_name')}\n"
                    result_str += f"    下载：{f.get('file_url')}\n"
            else:
                result_str += "附件：无\n"

            # 标签
            tags = item.get("tag", [])
            if tags:
                tag_str = ", ".join([t["name"] for t in tags])
                result_str += f"标签：{tag_str}\n"
            else:
                result_str += "标签：无\n"

            # 提示
            hints = item.get("hints", [])
            result_str += f"提示数量：{len(hints)}\n"

            # 排行
            ranking = item.get("ranking", [])
            if ranking:
                result_str += "前三解题者：\n"
                for r_idx, r in enumerate(ranking, 1):
                    result_str += f"  {r_idx}. {r.get('name')} (ID:{r.get('id')})\n"
            else:
                result_str += "暂无解题排行\n"

            # 镜像
            result_str += f"题目镜像：{item.get('image') or '无'}\n"

            result_str += f"{'-'*50}\n"

        return result_str
    
    def get_race_theoretical_info(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/theoretical_info"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "【错误】Token 无效或过期"
        if resp.status_code != 200:
            return f"【错误】请求失败:{resp.status_code}"

        data = resp.json().get("results", {})

        return (
            f"【状态】成功\n"
            f"【考试名称】{data.get('name')}\n"
            f"【开始时间】{data.get('start_time')}\n"
            f"【结束时间】{data.get('end_time')}\n"
            f"【答题时限】{data.get('answer_time_limit')}分钟\n"
            f"【总分】{data.get('total_score')}\n"
            f"【题目数量】{data.get('count')}\n"
            f"【允许尝试次数】{data.get('allow_able_answer_attempts')}\n"
            f"【是否可撤回】{'是' if data.get('can_undo_answers') else '否'}\n"
            f"【是否已提交】{'是' if data.get('answer_status') else '否'}\n"
        )
    
    def get_theoretical_questions(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/theoretical/challenge?page=1&page_size=100"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "【错误】Token 无效"
        if resp.status_code != 200:
            return f"【错误】请求失败:{resp.status_code}"

        data_json = resp.json()

        result = "【状态】成功\n"

        for idx, q in enumerate(data_json.get("results", []), 1):
            result += f"\n【题目{idx}】\n"
            result += f"ID：{q.get('id')}\n"
            result += f"题目：{q.get('question')}\n"
            result += f"类型：{q.get('type')}\n"
            result += f"分值：{q.get('score')}\n"

            for c in q.get("choices", []):
                result += f"  - 选项ID：{c.get('id')} 内容：{c.get('text')}\n"

        return result
    
    def start_theoretical_exam(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/record_answer"

        resp = requests.get(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】无法开始考试"

        data = resp.json()

        return (
            f"【状态】考试已开始\n"
            f"【记录ID】{data.get('id')}\n"
            f"【赛事ID】{data.get('race')}\n"
            f"【团队ID】{data.get('team')}\n"
            f"【开始时间】{data.get('create_time')}\n"
        )
    def submit_theoretical_answer(self, race_id: int, record_id: int, question_id: int, choice_ids: list) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}

        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/record_submissions"

        payload = {
            "id": str(race_id),
            "solves": record_id,
            "challenge": question_id,
            "choice": choice_ids
        }

        resp = requests.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            return "【错误】提交失败"

        data = resp.json()

        return (
            f"【提交成功】\n"
            f"记录ID：{data.get('solves')}\n"
            f"题目ID：{data.get('challenge')}\n"
            f"提交答案：{data.get('answer')}\n"
            f"是否正确：{'是' if data.get('type') else '否'}\n"
        )
    
    def get_theoretical_result(self, record_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/solves/{record_id}"

        resp = requests.get(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】获取成绩失败"

        data = resp.json()

        return (
            f"【考试结果】\n"
            f"记录ID：{data.get('id')}\n"
            f"用户名：{data.get('username')}\n"
            f"团队ID：{data.get('team')}\n"
            f"得分：{data.get('score')}\n"
            f"题目数：{data.get('count')}\n"
            f"是否已提交：{'是' if data.get('is_submitted') else '否'}\n"
            f"开始时间：{data.get('create_time')}\n"
            f"结束时间：{data.get('end_time')}\n"
        )
    # https://www.qsnctf.com/api/api/races/135/target_team_info 获取靶场团队信息
    def get_target_team_info(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target_team_info"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "【错误】Token 无效或过期"

        if resp.status_code != 200:
            return f"【错误】获取靶场团队信息失败:{resp.status_code}"

        data = resp.json()

        if "detail" in data:
            return f"【错误】{data.get('detail')}"

        info = data.get("results", {})

        return (
            f"【状态】成功\n"
            f"【团队ID】{info.get('id')}\n"
            f"【团队名称】{info.get('name')}\n"
            f"【题目总数】{info.get('count')}\n"
            f"【已解题数】{info.get('solves_count')}\n"
            f"【当前得分】{info.get('score')}\n"
            f"【当前排名】{info.get('rank')}\n"
            f"【最早解题数】{info.get('team_earliest_counts')}\n"
        )

    def get_target_challenges(self, race_id: int, page: int = 1, page_size: int = 8) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target/challenge?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】获取靶场题目失败"

        data = resp.json()

        result = f"【状态】成功\n"
        result += f"【题目总数】{data.get('count')}\n\n"

        for item in data.get("results", []):
            result += f"====================\n"
            result += f"【题目ID】{item.get('id')}\n"
            result += f"【题目名称】{item.get('question')}\n"
            result += f"【难度】{item.get('difficulty')}\n"
            result += f"【描述】{item.get('description')}\n\n"

            result += f"【任务列表】\n"
            for task in item.get("task", []):
                result += f"  - 任务ID: {task.get('id')}\n"
                result += f"    名称: {task.get('task_name')}\n"
                result += f"    分值: {task.get('task_score')}\n"
                result += f"    状态: {'已完成' if task.get('status') else '未完成'}\n"
                result += f"    类型: {'Flag题' if task.get('type') == 1 else '脚本检测'}\n"
                result += f"    描述: {task.get('description')}\n\n"

        return result

    def start_target_vm(self, race_id: int, challenge_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target/{challenge_id}/vm"

        resp = requests.post(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】启动靶场失败"

        data = resp.json()

        return (
            f"【状态】启动成功\n"
            f"【容器ID】{data.get('container_id')}\n"
            f"【VM ID】{data.get('vm_id')}\n"
            f"【访问地址】{data.get('docker_url')[0]}\n"
            f"【剩余时间】{data.get('second')} 秒\n"
        )

    def get_target_detail(self, race_id: int, challenge_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target/challenge?page=1&page_size=100"

        resp = requests.get(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】获取题目详情失败"

        data = resp.json()

        for item in data.get("results", []):
            if item.get("id") == challenge_id:
                result = f"【题目名称】{item.get('question')}\n"
                result += f"【描述】{item.get('description')}\n\n"

                for task in item.get("task", []):
                    result += f"----------------\n"
                    result += f"任务ID: {task.get('id')}\n"
                    result += f"名称: {task.get('task_name')}\n"
                    result += f"描述: {task.get('description')}\n"
                    result += f"分值: {task.get('task_score')}\n"
                    result += f"状态: {'已完成' if task.get('status') else '未完成'}\n"

                return result

        return "【错误】未找到该题目"

    def check_target_task(self, race_id: int, challenge_id: int, task_id: int, vm_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target/{challenge_id}/check"

        payload = {
            "id": str(race_id),
            "challenge_id": challenge_id,
            "task_id": task_id,
            "vm_id": vm_id
        }

        resp = requests.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            return "【错误】检测任务失败"

        # ✅ 直接返回原始 JSON 字符串
        return resp.text


    def submit_target_flag(self, race_id: int, challenge_id: int, task_id: int, flag: str) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target/{challenge_id}/flag"

        payload = {
            "id": str(race_id),
            "challenge_id": challenge_id,
            "task_id": task_id,
            "flag": flag
        }

        resp = requests.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            return "【错误】提交Flag失败"

        # ✅ 直接返回原始 JSON 字符串
        return resp.text

    def get_target_vm_list(self, race_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target_vm"

        resp = requests.get(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】获取靶机列表失败"

        data = resp.json()

        result = f"【状态】成功\n"
        result += f"【运行中靶机数量】{data.get('count')}\n\n"

        for vm in data.get("results", []):
            result += f"====================\n"
            result += f"【容器ID】{vm.get('id')}\n"
            result += f"【用户】{vm.get('user_name')}\n"
            result += f"【队伍】{vm.get('team_name')}\n"
            result += f"【题目】{vm.get('challenge_name')}\n"
            result += f"【分类】{vm.get('category_name')}\n"
            result += f"【访问地址】{vm.get('container_link')}\n"
            result += f"【Pod名称】{vm.get('pod_name')}\n"
            result += f"【创建时间】{vm.get('create_time')}\n"
            result += f"【销毁时间】{vm.get('destruction_time')}\n"
            result += f"【是否已销毁】{'是' if vm.get('is_destruction') else '否'}\n\n"

            challenge = vm.get("challenge", {})
            result += f"【题目信息】\n"
            result += f"  ID: {challenge.get('id')}\n"
            result += f"  名称: {challenge.get('question')}\n"
            result += f"  难度: {challenge.get('difficulty')}\n"
            result += f"  描述: {challenge.get('description')}\n\n"

        return result

    def destroy_target_vm(self, vm_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/target_vm/{vm_id}"

        resp = requests.delete(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】销毁靶机失败"

        # ✅ 原始返回
        return resp.text
    
    def renew_target_vm(self, vm_id: int) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/target_vm/{vm_id}"

        resp = requests.put(url, headers=headers)

        if resp.status_code != 200:
            return "【错误】续期靶机失败"

        # ✅ 原始返回
        return resp.text

    def get_race_notice(self, race_id: int, page: int = 1, page_size: int = 10, notice_type: int = 1) -> str:
        """
        获取比赛公告

        参数:
            race_id: 比赛ID
            page: 页码
            page_size: 每页数量
            notice_type: 公告类型（一般填1）

        返回:
            公告信息（文本）
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/notice?type={notice_type}&page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取公告失败：{resp.status_code}"

        data = resp.json()

        results = data.get("results", [])
        if not results:
            return "暂无公告"

        notice_text = "【比赛公告列表】\n"

        for i, item in enumerate(results, 1):
            content = item.get("content", "")
            # 去掉简单HTML标签（这里只处理<p>，够用了）
            content = content.replace("<p>", "").replace("</p>", "")

            notice_text += (
                f"\n【公告{i}】\n"
                f"标题：{item.get('title')}\n"
                f"内容：{content}\n"
                f"发布人：{item.get('user_name')}\n"
                f"发布时间：{item.get('create_time')}\n"
                f"是否重要：{'是' if item.get('is_important') else '否'}\n"
            )

        notice_text += f"\n【总数】{data.get('count')}"

        return notice_text

    def get_repeat_user(self, race_id: int, page: int = 1, page_size: int = 15) -> str:
        """
        获取反作弊监控预警（原始JSON）

        参数:
            race_id: 比赛ID
            page: 页码
            page_size: 每页数量

        返回:
            原始JSON字符串
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/repeat_user/{race_id}?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取反作弊监控失败：{resp.status_code}"

        return resp.text  # 直接返回原始JSON

    def get_solving_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/solving_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取解题榜失败：{resp.status_code}"

        data = resp.json()

        text = "【解题榜单】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += f"\n第{i}名：{item.get('team_name')}（总分：{item.get('score')}）\n"

            for c in item.get("challenge", []):
                tag = "🥇" if c.get("is_first") else "🥈" if c.get("is_second") else "🥉" if c.get("is_third") else ""
                text += f"  - {c.get('question')}（{c.get('score')}分）{tag}\n"

        return text

    def get_question_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/question_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取题目榜失败：{resp.status_code}"

        data = resp.json()

        text = "【题目榜单】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n{i}. {item.get('challenge_name')}\n"
                f"分类：{item.get('category_name')}\n"
                f"解出次数：{item.get('max_correct_submission_count')}\n"
                f"分值：{item.get('score')}\n"
            )

        return text

    def get_score_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/score_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取积分榜失败：{resp.status_code}"

        data = resp.json()

        text = "【积分榜】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n第{i}名：{item.get('name')}\n"
                f"分数：{item.get('score')}\n"
                f"解题数：{item.get('count')}\n"
                f"时间：{item.get('solve_time')}\n"
            )

        return text

    def get_individual_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/individual_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取个人榜失败：{resp.status_code}"

        data = resp.json()

        text = "【个人榜单】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n第{i}名：{item.get('name')}（{item.get('team_name')}）\n"
                f"分数：{item.get('score')} 解题数：{item.get('count')}\n"
            )

        return text
    
    def get_theory_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/theory_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取理论榜失败：{resp.status_code}"

        data = resp.json()

        text = "【理论榜单】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n第{i}名：{item.get('team_name')}\n"
                f"得分：{item.get('score')}/{item.get('total_score')}\n"
                f"答题数：{item.get('answer_count')}\n"
            )

        return text
    
    def get_target_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/target_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取靶场榜失败：{resp.status_code}"

        data = resp.json()

        text = "【靶场榜单】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n第{i}名：{item.get('team_name')}\n"
                f"得分：{item.get('total_score')} 完成数：{item.get('solved_challenges')}\n"
            )

        return text
    
    def get_overall_leaderboard(self, race_id: int, page=1, page_size=20) -> str:
        headers = {"Authorization": f"Bearer {self.token}"}
        url = f"{PLATFORM_API_URL}api/api/races/{race_id}/overall_leaderboard?page={page}&page_size={page_size}"

        resp = requests.get(url, headers=headers)

        if resp.status_code == 401:
            return "Token 无效或已过期"
        if resp.status_code != 200:
            return f"获取总榜失败：{resp.status_code}"

        data = resp.json()

        text = "【竞赛总榜】\n"

        for i, item in enumerate(data.get("results", []), 1):
            text += (
                f"\n第{i}名：{item.get('team_name')}\n"
                f"总分：{item.get('total_score')}\n"
                f"CTF：{item.get('ctf_score')} 理论：{item.get('theoretical_score')} 靶场：{item.get('target_proportion_score')}\n"
            )

        return text