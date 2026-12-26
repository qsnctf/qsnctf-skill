# 青少年CTF平台 API 接口清单（API-Key）

> 脚本实现：`scripts/qsnctf_api.py`（`QSNCTFClient`），下面列出的接口均有对应方法；可用 `python scripts/qsnctf_api.py list` 查看方法名。

基础地址：`https://www.qsnctf.com`；认证头：`X-API-Key: <tsk_...>`。

> 写操作请在执行前向用户说明并确认；Flag、考试答案、容器/靶机销毁等操作不可逆或影响比赛成绩。

## 公开接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/settings` | 平台设置（网站名称、版权、备案等） |

## 个人与日常

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/profile` | 获取当前用户信息，验证 Key 有效性 | 只读 |
| POST | `/api/api/sign_in` | 每日签到 | 写，需确认 |
| GET | `/api/api/index_notice?page=1&page_size=6` | 平台公告列表 | 只读 |
| GET | `/api/api/challenge_tags?page=1` | 热门题目标签 | 只读 |

## 练习场（默认 race_id=5）

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/api/races/5/category` | 练习场题目分类 | 只读 |
| GET | `/api/api/races/5/ctf/challenge?page=1&page_size=500&category=&difficulty=&keyword=` | 练习场题目列表，支持分类/难度/关键词/是否已答/是否收藏/tag_ids 筛选 | 只读 |
| POST | `/api/api/races/5/challenge/{challenge_id}/flag` | 提交练习场 Flag，body `{flag}` | 写，需确认 |
| POST | `/api/api/races/5/challenge/{challenge_id}/docker` | 启动练习场容器 | 写，需确认 |
| GET | `/api/api/races/5/container` | 练习场容器列表 | 只读 |
| DELETE | `/api/api/docker/{container_id}` | 销毁容器 | 写，需确认 |
| PUT | `/api/api/docker/{container_id}` | 续期容器 | 写，需确认 |
| GET | `/api/api/races/5/dynamic?page=1&page_size=20` | 练习场解题动态 | 只读 |
| GET | `/api/api/races/5/score_leaderboard?page=1&page_size=20` | 练习场积分排行榜 | 只读 |
| GET | `/api/api/gold_coin_summary?page=1&page_size=20` | 金币排行榜 | 只读 |

## 赛事公共信息

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/api/tags` | 赛事形式/标签 | 只读 |
| GET | `/api/api/races?page=1&page_size=20` | 赛事列表（含报名状态） | 只读 |
| GET | `/api/api/races/{race_id}/team_info` | 当前用户/队伍赛事信息 | 只读 |
| GET | `/api/api/races/{race_id}/notice?type=1&is_important=true` | 赛事重要通知 | 只读 |
| GET | `/api/api/races/{race_id}/notice?page=1&page_size=10` | 赛事公告列表 | 只读 |
| GET | `/api/api/races/{race_id}/dynamic?page=1&page_size=8&is_ctf=true` | 赛事 CTF 动态 | 只读 |
| GET | `/api/api/races/{race_id}/theoretical_dynamic` | 赛事理论动态 | 只读 |
| POST | `/api/api/races/{race_id}/individual_competition` | 报名个人赛/按赛事规则报名 | 写，需确认 |
| DELETE | `/api/api/races/{race_id}/cancel_individual_competition` | 取消赛事报名 | 写，需确认 |

## 赛事 CTF

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/api/races/{race_id}/category` | 赛事 CTF 题目分类 | 只读 |
| GET | `/api/api/races/{race_id}/ctf/challenge?page=1&page_size=8` | 赛事 CTF 题目列表 | 只读 |
| POST | `/api/api/races/{race_id}/challenge/{challenge_id}/flag` | 提交赛事 CTF Flag，body `{flag}` | 写，需确认 |
| POST | `/api/api/races/{race_id}/challenge/{challenge_id}/docker` | 启动赛事 CTF 容器 | 写，需确认 |
| GET | `/api/api/races/{race_id}/container` | 赛事容器列表 | 只读 |
| DELETE | `/api/api/docker/{container_id}` | 销毁容器 | 写，需确认 |
| PUT | `/api/api/docker/{container_id}` | 续期容器 | 写，需确认 |

## 理论考试

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/api/races/{race_id}/theoretical_info` | 理论考试信息（时间、题数、时限、总分） | 只读 |
| GET | `/api/api/races/{race_id}/theoretical/challenge?page=1&page_size=100` | 理论题目列表 | 只读 |
| GET | `/api/api/races/{race_id}/record_answer` | 开始理论考试，返回 record_id（开始后计时） | 写，需确认 |
| POST | `/api/api/races/{race_id}/record_submissions` | 提交单题答案 | 写，需确认 |
| GET | `/api/api/solves/{record_id}` | 理论考试成绩 | 只读 |
| GET | `/api/api/races/{race_id}/team_theoretical` | 队伍理论成绩 | 只读 |

注意：理论考试开始和提交答案会直接影响考试成绩，必须先向用户说明并取得确认；若赛事没有理论试卷，接口可能返回 404/500，不要重复调用。

## 靶场

| 方法 | 路径 | 说明 | 风险 |
|---|---|---|---|
| GET | `/api/api/target/{race_id}/category` | 靶场题目分类 | 只读 |
| GET | `/api/api/races/{race_id}/target_team_info` | 靶场团队信息 | 只读 |
| GET | `/api/api/races/{race_id}/target/challenge?page=1&page_size=8` | 靶场题目列表 | 只读 |
| GET | `/api/api/races/{race_id}/target/challenge?page=1&page_size=100` | 获取靶场任务详情（筛选题目后使用） | 只读 |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/vm` | 启动靶机 | 写，需确认 |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/check` | 校验靶场任务（自动检测类） | 写，需确认 |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/flag` | 提交靶场任务 Flag | 写，需确认 |
| GET | `/api/api/races/{race_id}/target_vm` | 靶机运行列表 | 只读 |
| DELETE | `/api/api/target_vm/{vm_id}` | 销毁靶机 | 写，需确认 |
| PUT | `/api/api/target_vm/{vm_id}` | 续期靶机 | 写，需确认 |

## 排行榜与监控

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/api/races/{race_id}/score_leaderboard?page=1&page_size=20` | 赛事积分榜 |
| GET | `/api/api/races/{race_id}/solving_leaderboard?page=1&page_size=20` | 解题榜 |
| GET | `/api/api/races/{race_id}/question_leaderboard?page=1&page_size=20` | 题目榜 |
| GET | `/api/api/races/{race_id}/individual_leaderboard?page=1&page_size=20` | 个人榜 |
| GET | `/api/api/races/{race_id}/theory_leaderboard?page=1&page_size=20` | 理论榜 |
| GET | `/api/api/races/{race_id}/target_leaderboard?page=1&page_size=20` | 靶场榜 |
| GET | `/api/api/races/{race_id}/overall_leaderboard?page=1&page_size=20` | 总榜 |
| GET | `/api/api/repeat_user/{race_id}?page=1&page_size=15` | 反作弊预警（仅赛事管理员权限可用） |

## WP 相关（按需）

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/api/races/{race_id}/wp` | 查看当前赛事 WP 提交情况 |
| POST | `/api/api/races/{race_id}/wp` | 提交当前赛事 WP，body `{file: 文件ID}`；需先上传文件并用确认 |
| GET | `/api/api/my_wp_contribute?page=1&page_size=10` | 我的 WP 投稿列表 |
| GET | `/api/api/wp_contribute_record?challenge_id={id}` | 练习场题目 WP 列表 |

## 错误与安全提示

- `401`：API-Key 无效或已过期；提醒用户到个人中心刷新 Key。
- `403 api_key_forbidden_endpoint`：API-Key 无权访问该接口（管理端/账号安全等），不要尝试绕过。
- `403 api_key_forbidden_for_race`：当前比赛禁止 API-Key 调用，改用网页或正常登录操作。
- `404`：赛事/题目/理论试卷不存在或该赛事没有此类内容。
- 不要在公开渠道发送 API-Key；不要在日志、截图、代码或提交记录中保存真实 Key。
