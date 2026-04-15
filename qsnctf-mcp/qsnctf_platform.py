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