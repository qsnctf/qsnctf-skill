# 平台功能接口
import requests
from typing import Dict, Any, Optional
from dataclasses import dataclass

# 全局变量
PLATFORM_API_URL = "https://www.qsnctf.com/"

def get_platform_settings() -> PlatformSettings:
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
