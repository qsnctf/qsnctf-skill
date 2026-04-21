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

    def sign_in_status(self):
        """
        获取签到状态。
        """
        response = requests.get(PLATFORM_API_URL + "/api/api/sign_in", headers={"Authorization": f"Bearer {self.token}"})
        if response.status_code != 200:
            if response.status_code == 401:
                return "Token 无效或已过期"
            else:
                return f"获取签到状态失败：{response.status_code}"
        response.raise_for_status()
        return self._format_user_info(response.json())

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
    
    def get_practice_challenge_types(self):
        """
        获取练习场题目类型。
        """
        headers = {"Authorization": f"Bearer {self.token}"}

        response = requests.get(f"{PLATFORM_API_URL}/api/api/races/5/category", headers=headers)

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