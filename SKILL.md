---
name: qsnctf-platform
description: Use when 用API-Key操作青少年CTF平台功能。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [qsnctf, platform, api-key, chinese]
    related_skills: [qsnctf-mcp-server]
---

# 青少年CTF平台 Skill

## 让 AI 安装（复制以下提示词）

```text
请安装并启用青少年CTF Skill：读取 https://github.com/qsnctf/qsnctf-skill 中的 SKILL.md、references/api.md 和 scripts/qsnctf_api.py，按 Skill 说明使用；操作平台前先提醒我提供以 tsk_ 开头的青少年CTF API-Key，并遵守 Skill 中的安全要求与写操作确认规则。
```

## When to Use

当用户要求操作青少年CTF平台（www.qsnctf.com）时使用，包括个人资料、签到、公告、练习场、赛事报名、CTF/理论/靶场题目、容器/靶机、排行榜、动态、WP 等平台现有功能。

## 首次使用：安全获取 API-Key

1. 先检查环境变量 `QSNCTF_API_KEY` 是否已有配置。
2. 没有配置时，用中文提醒用户：
   > 请提供青少年CTF平台 API-Key（以 `tsk_` 开头），可在平台“个人中心 → 我的API-Key”中获取或生成。请只在私聊中提供，不要在公开群聊、截图、录屏或代码仓库中暴露完整 Key；如怀疑泄露，请立即到平台刷新 API-Key。
3. 用户提供 Key 后，只把它用于本次请求的请求头 `X-API-Key`，不要复述完整 Key，不要写入最终回答、文件、README、日志或提交记录，不要打印在命令输出中。
4. 如果用户要求查看、刷新、开关 API-Key，引导用户到网页个人中心“我的API-Key”操作；不要尝试用 API-Key 调用密钥管理接口。
5. 如用户已在对话中暴露完整 Key，操作前提醒其测完立即刷新。

## 鉴权与请求

- 基础地址：`https://www.qsnctf.com`
- 认证头：`X-API-Key: <API-Key>`（仅 `tsk_` 开头的 API-Key 使用此头；旧的 Bearer Token 方式仅作兼容）
- 可使用本 Skill 的辅助脚本读取环境变量 `QSNCTF_API_KEY`，避免把 Key 放进命令行参数或文件：
  `python scripts/qsnctf_api.py get_profile`
- 不要调用 `/admin/**`、`/api/admin/**`、`/api/api_key*`、`/api/auth/**`、`/challenge_password`、`/login_out`、`/forget_password`、`/update_phone_number`、`/update_email`，也不要修改 `/profile`；这些接口会被 API-Key 鉴权拒绝，账号安全操作应要求用户登录网页完成。
- 不要尝试访问其他用户账号、后台管理接口或绕过权限；遇到 401/403 如实告知原因。

## 操作原则

- 只读操作（个人资料、列表、详情、排行榜、公告、动态等）可在用户提出需求后直接查询。
- 写操作（签到、提交 Flag、启动/销毁/续期容器或靶机、报名/取消报名、提交理论考试答案、上传/提交 WP 等）执行前，先用中文说明将执行的动作、参数和可能后果，并等待用户确认；提交 Flag、销毁容器/靶机、提交考试答案等不可逆操作建议二次确认。
- 容器和靶机通常有有效期，启动/续期前提醒用户；不要批量开启或销毁资源。
- 不采集、不回显 Flag 明文、API-Key、密码等敏感信息；返回结果用中文归纳，保留关键字段，避免整段原始 JSON 刷屏。
- 所有 API 调用失败时给出状态码和平台返回的 `detail`，不要把 Key 带进错误信息。
- 用户习惯用名称而不是 ID：先调用列表接口（如 `get_races`、`get_practice_categories`、`get_practice_challenges`、`get_race_challenges`）按赛事名称、时间、题目名称匹配定位；匹配到多个时向用户确认具体是哪一场/哪一道，不要把内部 ID 反问给用户。

## 功能范围

所有平台接口方法和地址已集中到 `scripts/qsnctf_api.py` 的 `QSNCTFClient` 中，可用 `python scripts/qsnctf_api.py list` 查看完整方法列表；参数、风险等级见 `references/api.md`，覆盖：

- 平台公开设置、个人资料、每日签到、公告、题目标签
- 练习场题目分类、题目列表、提交 Flag、容器启动/列表/销毁/续期、动态、积分榜、金币记录
- 赛事列表/标签、团队信息、公告、个人赛报名/取消、动态
- 赛事 CTF 题目分类/列表/提交 Flag/容器管理
- 理论考试信息、开始考试、题目、提交答案、成绩、队伍理论成绩
- 靶场分类、团队信息、题目列表、任务详情、启动/销毁/续期靶机、任务校验/提交 Flag
- 赛事各类排行榜、反作弊预警（仅管理员权限可调用）
- 公告/通知/WP 相关接口说明

## 常见流程速查

- 练习场做题：确认 Key → `GET /api/profile` → `GET /api/api/races/5/category` → `GET /api/api/races/5/ctf/challenge` → 需要环境时启动容器 → 用户确认后提交 Flag。
- 赛事 CTF：`GET /api/api/races` 获取 race_id → 查看团队/公告 → 用户确认后报名 → 获取赛事分类/题目 → 提交 Flag/管理容器。
- 理论考试：先在用户明确开始考试后再调用开始接口；提交答案统一确认，避免误提交或超时。
- 靶场：获取靶场题目和任务详情 → 启动靶机 → 用户确认后提交 Flag 或校验任务 → 用完后按需销毁/续期。
