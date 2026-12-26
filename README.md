# 青少年CTF Skill

青少年CTF 官方 AI 助手 Skill，用于让 AI 助手通过平台 API-Key 操作青少年CTF平台现有功能。

原 MCP 方案已切换为 Skill，仓库内容现在以 Skill 形式维护。

## 让 AI 安装（复制以下提示词）

```text
请安装并启用青少年CTF Skill：读取 https://github.com/qsnctf/qsnctf-skill 中的 SKILL.md、references/api.md 和 scripts/qsnctf_api.py，按 Skill 说明使用；操作平台前先提醒我提供以 tsk_ 开头的青少年CTF API-Key，并遵守 Skill 中的安全要求与写操作确认规则。
```

## 文件说明

- `SKILL.md`：Skill 主说明与操作规范
- `references/api.md`：平台 API-Key 接口清单
- `scripts/qsnctf_api.py`：完整平台 API 客户端，所有接口方法/地址均在此脚本中；读取环境变量 `QSNCTF_API_KEY`

## 使用方式

1. 登录青少年CTF平台，在“个人中心 → 我的API-Key”获取 API-Key（以 `tsk_` 开头）。
2. 在支持 Skill 的 AI 助手中加载本 Skill。
3. AI 助手会提醒你提供 API-Key，然后使用请求头 `X-API-Key` 调用平台接口。
4. 写操作（提交 Flag、启动/销毁容器或靶机、报名、提交理论答案等）会先向你确认。

## 安全提醒

- 不要在公开群聊、截图、录屏、代码仓库或日志中暴露完整 API-Key。
- 如怀疑泄露，请立即到平台刷新 API-Key。
- 旧版 Bearer Token 方式不再作为主要方式，推荐统一使用 API-Key。
