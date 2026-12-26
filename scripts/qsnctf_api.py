#!/usr/bin/env python3
"""青少年CTF平台 API-Key 客户端脚本。

所有平台接口方法和地址都集中在本脚本的 QSNCTFClient 中。
API-Key 从环境变量 QSNCTF_API_KEY 读取，不要把 Key 写在命令行参数或文件里。

示例：
    export QSNCTF_API_KEY="tsk_xxx"
    python scripts/qsnctf_api.py get_profile
    python scripts/qsnctf_api.py get_practice_categories race_id=5
    python scripts/qsnctf_api.py get_practice_challenges race_id=5 category=6 difficulty=1
    python scripts/qsnctf_api.py list
"""
import argparse
import inspect
import json
import os
import sys
import requests


class QSNCTFError(RuntimeError):
    def __init__(self, status, data):
        self.status = status
        self.data = data
        super().__init__(f"HTTP {status}: {data}")


class QSNCTFClient:
    def __init__(self, api_key=None, base_url=None, timeout=30):
        self.api_key = (api_key or os.environ.get("QSNCTF_API_KEY", "")).strip()
        if not self.api_key:
            raise QSNCTFError(401, "缺少 API-Key，请先设置环境变量 QSNCTF_API_KEY")
        self.base_url = (base_url or os.environ.get("QSNCTF_BASE_URL", "https://www.qsnctf.com")).rstrip("/")
        if self.api_key.startswith("tsk_"):
            self.headers = {"X-API-Key": self.api_key}
        else:
            # 兼容旧 Bearer Token；推荐统一使用 tsk_ 开头的 API-Key
            self.headers = {"Authorization": f"Bearer {self.api_key}"}
        self.timeout = timeout
        self.session = requests.Session()

    def request(self, method, path, params=None, json_body=None):
        url = f"{self.base_url}/{path.lstrip('/')}"
        resp = self.session.request(
            method.upper(),
            url,
            headers=self.headers,
            params=params or None,
            json=json_body,
            timeout=self.timeout,
        )
        try:
            data = resp.json()
        except Exception:
            data = {"text": resp.text[:2000]}
        if resp.status_code >= 400:
            raise QSNCTFError(resp.status_code, data)
        return data

    @staticmethod
    def _params(**kwargs):
        out = {}
        for k, v in kwargs.items():
            if v is None:
                continue
            if isinstance(v, bool):
                out[k] = "true" if v else "false"
            elif isinstance(v, (list, tuple)):
                out[k] = ",".join(str(x) for x in v)
            else:
                out[k] = v
        return out

    # ---------------- 平台与个人 ----------------
    def get_settings(self):
        """GET /api/settings：平台公开设置。"""
        return self.request("GET", "/api/settings")

    def get_profile(self):
        """GET /api/profile：获取当前用户信息并验证 API-Key。"""
        return self.request("GET", "/api/profile")

    def verify(self):
        """验证 API-Key，返回用户信息。"""
        return self.get_profile()

    def sign_in(self):
        """POST /api/api/sign_in：每日签到（写操作，需确认）。"""
        return self.request("POST", "/api/api/sign_in")

    def get_index_notice(self, page=1, page_size=6):
        """GET /api/api/index_notice：平台公告。"""
        return self.request("GET", "/api/api/index_notice", params=self._params(page=page, page_size=page_size))

    def get_challenge_tags(self, page=1):
        """GET /api/api/challenge_tags：热门题目标签。"""
        return self.request("GET", "/api/api/challenge_tags", params=self._params(page=page))

    def get_tags(self):
        """GET /api/api/tags：赛事形式/标签。"""
        return self.request("GET", "/api/api/tags")

    # ---------------- 练习场 ----------------
    def get_practice_categories(self, race_id=5):
        """GET /api/api/races/{race_id}/category：练习场/赛事题目分类。"""
        return self.request("GET", f"/api/api/races/{race_id}/category")

    def get_practice_challenges(
        self,
        race_id=5,
        category=None,
        category_id=None,
        difficulty=None,
        keyword=None,
        user_answer=None,
        user_favorite=None,
        tag_ids=None,
        page=1,
        page_size=500,
    ):
        """GET /api/api/races/{race_id}/ctf/challenge：CTF 题目列表。"""
        if category is None:
            category = category_id
        params = self._params(
            category=category,
            difficulty=difficulty,
            keyword=keyword,
            user_answer=user_answer,
            user_favorite=user_favorite,
            tag_ids=tag_ids,
            page=page,
            page_size=page_size,
        )
        return self.request("GET", f"/api/api/races/{race_id}/ctf/challenge", params=params)

    def submit_flag(self, challenge_id, flag, race_id=5):
        """POST /api/api/races/{race_id}/challenge/{challenge_id}/flag：提交题目 Flag（需确认）。"""
        body = {"challenge_id": challenge_id, "flag": flag, "id": race_id}
        return self.request("POST", f"/api/api/races/{race_id}/challenge/{challenge_id}/flag", json_body=body)

    def start_container(self, challenge_id, race_id=5):
        """POST /api/api/races/{race_id}/challenge/{challenge_id}/docker：启动容器（需确认）。"""
        return self.request("POST", f"/api/api/races/{race_id}/challenge/{challenge_id}/docker")

    def get_containers(self, race_id=5):
        """GET /api/api/races/{race_id}/container：容器列表。"""
        return self.request("GET", f"/api/api/races/{race_id}/container")

    def delete_container(self, container_id):
        """DELETE /api/api/docker/{container_id}：销毁容器（需确认）。"""
        return self.request("DELETE", f"/api/api/docker/{container_id}")

    def renew_container(self, container_id):
        """PUT /api/api/docker/{container_id}：续期容器（需确认）。"""
        return self.request("PUT", f"/api/api/docker/{container_id}")

    def get_dynamic(self, race_id=5, page=1, page_size=20):
        """GET /api/api/races/{race_id}/dynamic：解题动态。"""
        return self.request("GET", f"/api/api/races/{race_id}/dynamic", params=self._params(page=page, page_size=page_size))

    def get_score_leaderboard(self, race_id=5, page=1, page_size=20):
        """GET /api/api/races/{race_id}/score_leaderboard：积分排行榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/score_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_gold_coin_summary(self, page=1, page_size=20):
        """GET /api/api/gold_coin_summary：金币排行榜。"""
        return self.request("GET", "/api/api/gold_coin_summary", params=self._params(page=page, page_size=page_size))

    # ---------------- 赛事 ----------------
    def get_races(self, page=1, page_size=20):
        """GET /api/api/races：赛事列表。"""
        return self.request("GET", "/api/api/races", params=self._params(page=page, page_size=page_size))

    def get_race_list(self, page=1, page_size=20):
        """get_races 的别名。"""
        return self.get_races(page=page, page_size=page_size)

    def register_race(self, race_id):
        """POST /api/api/races/{race_id}/individual_competition：报名赛事（需确认）。"""
        return self.request("POST", f"/api/api/races/{race_id}/individual_competition")

    def cancel_race(self, race_id):
        """DELETE /api/api/races/{race_id}/cancel_individual_competition：取消报名（需确认）。"""
        return self.request("DELETE", f"/api/api/races/{race_id}/cancel_individual_competition")

    def get_race_team_info(self, race_id):
        """GET /api/api/races/{race_id}/team_info：赛事团队/个人参赛信息。"""
        return self.request("GET", f"/api/api/races/{race_id}/team_info")

    def get_race_notice(self, race_id, page=1, page_size=10, notice_type=1, is_important=None):
        """GET /api/api/races/{race_id}/notice：赛事公告。"""
        params = self._params(type=notice_type, page=page, page_size=page_size, is_important=is_important)
        return self.request("GET", f"/api/api/races/{race_id}/notice", params=params)

    def get_race_important_notice(self, race_id):
        """GET /api/api/races/{race_id}/notice?type=1&is_important=true：赛事重要通知。"""
        return self.request("GET", f"/api/api/races/{race_id}/notice", params={"type": 1, "is_important": "true"})

    def get_race_dynamic(self, race_id, page=1, page_size=8, is_ctf=True):
        """GET /api/api/races/{race_id}/dynamic：赛事动态。"""
        return self.request("GET", f"/api/api/races/{race_id}/dynamic", params=self._params(page=page, page_size=page_size, is_ctf=is_ctf))

    def get_race_theoretical_dynamic(self, race_id):
        """GET /api/api/races/{race_id}/theoretical_dynamic：理论考试动态。"""
        return self.request("GET", f"/api/api/races/{race_id}/theoretical_dynamic")

    def get_race_categories(self, race_id):
        """GET /api/api/races/{race_id}/category：赛事 CTF 题目分类。"""
        return self.request("GET", f"/api/api/races/{race_id}/category")

    def get_race_challenges(
        self,
        race_id,
        category=None,
        difficulty=None,
        keyword=None,
        user_answer=None,
        user_favorite=None,
        tag_ids=None,
        page=1,
        page_size=8,
    ):
        """GET /api/api/races/{race_id}/ctf/challenge：赛事 CTF 题目列表。"""
        params = self._params(
            category=category,
            difficulty=difficulty,
            keyword=keyword,
            user_answer=user_answer,
            user_favorite=user_favorite,
            tag_ids=tag_ids,
            page=page,
            page_size=page_size,
        )
        return self.request("GET", f"/api/api/races/{race_id}/ctf/challenge", params=params)

    # ---------------- 理论考试 ----------------
    def get_theoretical_info(self, race_id):
        """GET /api/api/races/{race_id}/theoretical_info：理论考试信息。"""
        return self.request("GET", f"/api/api/races/{race_id}/theoretical_info")

    def get_theoretical_questions(self, race_id, page=1, page_size=100):
        """GET /api/api/races/{race_id}/theoretical/challenge：理论题目列表。"""
        return self.request("GET", f"/api/api/races/{race_id}/theoretical/challenge", params=self._params(page=page, page_size=page_size))

    def start_theoretical_exam(self, race_id):
        """GET /api/api/races/{race_id}/record_answer：开始理论考试（写操作，会开始计时，需确认）。"""
        return self.request("GET", f"/api/api/races/{race_id}/record_answer")

    def submit_theoretical_answer(self, race_id, record_id, question_id, choice_ids):
        """POST /api/api/races/{race_id}/record_submissions：提交理论单题答案（需确认）。"""
        body = {"id": str(race_id), "solves": record_id, "challenge": question_id, "choice": choice_ids}
        return self.request("POST", f"/api/api/races/{race_id}/record_submissions", json_body=body)

    def get_theoretical_result(self, record_id):
        """GET /api/api/solves/{record_id}：理论考试成绩。"""
        return self.request("GET", f"/api/api/solves/{record_id}")

    def get_team_theoretical(self, race_id):
        """GET /api/api/races/{race_id}/team_theoretical：队伍理论成绩。"""
        return self.request("GET", f"/api/api/races/{race_id}/team_theoretical")

    # ---------------- 靶场 ----------------
    def get_target_categories(self, race_id):
        """GET /api/api/target/{race_id}/category：靶场题目分类。"""
        return self.request("GET", f"/api/api/target/{race_id}/category")

    def get_target_team_info(self, race_id):
        """GET /api/api/races/{race_id}/target_team_info：靶场团队信息。"""
        return self.request("GET", f"/api/api/races/{race_id}/target_team_info")

    def get_target_challenges(self, race_id, page=1, page_size=8, category=None, difficulty=None, keyword=None):
        """GET /api/api/races/{race_id}/target/challenge：靶场题目列表。"""
        params = self._params(page=page, page_size=page_size, category=category, difficulty=difficulty, keyword=keyword)
        return self.request("GET", f"/api/api/races/{race_id}/target/challenge", params=params)

    def get_target_detail(self, race_id, challenge_id):
        """从靶场题目列表中筛出指定题目详情（含 task 列表）。"""
        data = self.get_target_challenges(race_id, page=1, page_size=100)
        for item in data.get("results", []) if isinstance(data, dict) else []:
            if item.get("id") == challenge_id:
                return item
        return {"detail": "未找到该题目", "challenge_id": challenge_id}

    def start_target_vm(self, race_id, challenge_id):
        """POST /api/api/races/{race_id}/target/{challenge_id}/vm：启动靶机（需确认）。"""
        return self.request("POST", f"/api/api/races/{race_id}/target/{challenge_id}/vm")

    def check_target_task(self, race_id, challenge_id, task_id, vm_id):
        """POST /api/api/races/{race_id}/target/{challenge_id}/check：检测靶场任务（需确认）。"""
        body = {"id": str(race_id), "challenge_id": challenge_id, "task_id": task_id, "vm_id": vm_id}
        return self.request("POST", f"/api/api/races/{race_id}/target/{challenge_id}/check", json_body=body)

    def submit_target_flag(self, race_id, challenge_id, task_id, flag):
        """POST /api/api/races/{race_id}/target/{challenge_id}/flag：提交靶场 Flag（需确认）。"""
        body = {"id": str(race_id), "challenge_id": challenge_id, "task_id": task_id, "flag": flag}
        return self.request("POST", f"/api/api/races/{race_id}/target/{challenge_id}/flag", json_body=body)

    def get_target_vms(self, race_id):
        """GET /api/api/races/{race_id}/target_vm：运行中的靶机列表。"""
        return self.request("GET", f"/api/api/races/{race_id}/target_vm")

    def delete_target_vm(self, vm_id):
        """DELETE /api/api/target_vm/{vm_id}：销毁靶机（需确认）。"""
        return self.request("DELETE", f"/api/api/target_vm/{vm_id}")

    def renew_target_vm(self, vm_id):
        """PUT /api/api/target_vm/{vm_id}：续期靶机（需确认）。"""
        return self.request("PUT", f"/api/api/target_vm/{vm_id}")

    # ---------------- 排行榜 ----------------
    def get_solving_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/solving_leaderboard：解题榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/solving_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_question_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/question_leaderboard：题目榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/question_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_individual_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/individual_leaderboard：个人榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/individual_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_theory_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/theory_leaderboard：理论榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/theory_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_target_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/target_leaderboard：靶场榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/target_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_overall_leaderboard(self, race_id, page=1, page_size=20):
        """GET /api/api/races/{race_id}/overall_leaderboard：总榜。"""
        return self.request("GET", f"/api/api/races/{race_id}/overall_leaderboard", params=self._params(page=page, page_size=page_size))

    def get_repeat_user(self, race_id, page=1, page_size=15):
        """GET /api/api/repeat_user/{race_id}：反作弊预警（需赛事管理员权限）。"""
        return self.request("GET", f"/api/api/repeat_user/{race_id}", params=self._params(page=page, page_size=page_size))

    # ---------------- WP ----------------
    def get_wp(self, race_id):
        """GET /api/api/races/{race_id}/wp：查看赛事 WP 提交情况。"""
        return self.request("GET", f"/api/api/races/{race_id}/wp")

    def submit_wp(self, race_id, file_id):
        """POST /api/api/races/{race_id}/wp：提交赛事 WP（需确认）。"""
        return self.request("POST", f"/api/api/races/{race_id}/wp", json_body={"file": file_id})

    def get_my_wp_contribute(self, page=1, page_size=10):
        """GET /api/api/my_wp_contribute：我的 WP 投稿列表。"""
        return self.request("GET", "/api/api/my_wp_contribute", params=self._params(page=page, page_size=page_size))

    def get_wp_contribute_record(self, challenge_id):
        """GET /api/api/wp_contribute_record?challenge_id=...：题目 WP 列表。"""
        return self.request("GET", "/api/api/wp_contribute_record", params=self._params(challenge_id=challenge_id))


def _coerce(value, annotation):
    if annotation is bool:
        return str(value).lower() in ("1", "true", "yes", "on")
    if annotation is int:
        return int(value)
    if annotation is float:
        return float(value)
    if value[:1] in "[{" or value == "null":
        try:
            return json.loads(value)
        except Exception:
            pass
    return value


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("用法: python scripts/qsnctf_api.py <method> [key=value ...]")
        print("      python scripts/qsnctf_api.py list")
        return 0
    if sys.argv[1] == "list":
        for name, fn in inspect.getmembers(QSNCTFClient, inspect.isfunction):
            if name.startswith("_") or name in ("request",):
                continue
            sig = inspect.signature(fn)
            print(f"{name}{sig}")
        return 0
    method = sys.argv[1]
    kwargs = {}
    for token in sys.argv[2:]:
        if "=" not in token:
            print(f"参数必须是 key=value 形式：{token}", file=sys.stderr)
            return 2
        k, v = token.split("=", 1)
        kwargs[k] = v
    try:
        client = QSNCTFClient()
        fn = getattr(client, method)
        sig = inspect.signature(fn)
        converted = {}
        for k, v in kwargs.items():
            param = sig.parameters.get(k)
            if param is None:
                print(f"未知参数：{k}", file=sys.stderr)
                return 2
            converted[k] = _coerce(v, param.annotation)
        result = fn(**converted)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except QSNCTFError as exc:
        print(json.dumps({"ok": False, "status": exc.status, "detail": exc.data}, ensure_ascii=False, indent=2))
        return 1
    except Exception as exc:
        print(f"请求失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
