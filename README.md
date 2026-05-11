# 青少年CTF MCP
这是青少年CTF的官方MCP服务器，用于提供与平台交互的接口。

# 启动服务器
在项目的`qsnctf-mcp`目录下执行以下命令启动服务器：
```
python server.py
```
依赖：
- requests
- mcp[cli]
- structlog

# 开发导入Json

```json
{
  "mcpServers": {
    "qsnctf-mcp": {
      "type": "streamable-http",
      "url": "http://127.0.0.1:8000/mcp",
      "headers": {
        "Content-Type": "application/json"
      }
    }
  }
}
```

# 调试说明

在客户端如Trae、Cherry Studio等客户端中导入，随后开始对话后给出当前登录的Token，即可开始调试。

# 接口说明
基础域名：`https://www.qsnctf.com/`

## 一、无需登录（公开接口）
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/settings` | 获取平台基础设置（网站名称、版权、备案） | `get_platform_settings()` |

## 二、用户基础操作（需Token）
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/profile` | 验证Token有效性+获取个人信息 | `verify_token()` |
| POST | `/api/api/sign_in` | 平台每日签到 | `sign_in_platform()` |

## 三、练习场专属接口（固定试卷ID=5）
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/challenge_tags` | 获取热门题目标签（分页） | `get_popular_challenge_tags()` |
| GET | `/api/api/races/{race_id}/ctf/category` | 获取练习场题目分类 | `get_practice_challenge_types()` |
| GET | `/api/api/races/5/ctf/challenge` | 获取练习场所有题目（支持筛选） | `get_practice_challenges()` |
| POST | `/api/api/races/{id}/challenge/{challenge_id}/flag` | 提交练习场题目FLAG | `submit_flag()` |
| POST | `/api/api/races/{id}/challenge/{challenge_id}/docker` | 启动练习场题目Docker容器 | `start_container()` |
| GET | `/api/api/races/{id}/container` | 获取练习场容器列表 | `get_container_list()` |

## 四、通用容器管理接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| DELETE | `/api/api/docker/{container_id}` | 删除指定容器 | `del_container()` |
| PUT | `/api/api/docker/{container_id}` | 续期指定容器 | `renew_container()` |

## 五、平台通用信息接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/races/{id}/dynamic` | 获取平台动态列表 | `get_dynamic()` |
| GET | `/api/api/index_notice` | 获取平台首页通知 | `get_index_notice()` |
| GET | `/api/api/gold_coin_summary` | 获取金币排行榜 | `get_gold_coin_summary()` |
| GET | `/api/api/tags` | 获取赛事形式/赛事标签 | `get_race_tags()` |
| GET | `/api/api/races` | 获取赛事列表 | `get_raceaces()` |

## 六、赛事报名/团队信息接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| POST | `/api/api/races/{race_id}/individual_competition` | 个人赛报名 | `individual_competition()` |
| DELETE | `/api/api/races/{race_id}/cancel_individual_competition` | 取消个人赛报名 | `cancel_individual_competition()` |
| GET | `/api/api/races/{race_id}/team_info` | 获取赛事团队信息 | `get_race_team_info()` |
| GET | `/api/api/races/{race_id}/theoretical_dynamic` | 获取赛事理论动态 | `get_race_theoretical_dynamic()` |

## 七、赛事通知/公告接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/races/{race_id}/notice?type=1&is_important=true` | 获取赛事重要通知 | `get_race_important_notice()` |
| GET | `/api/api/races/{race_id}/notice` | 获取赛事全部公告 | `get_race_notice()` |

## 八、赛事CTF题目接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/target/{race_id}/category` | 获取赛事靶场题目分类 | `get_target_challenge_types()` |
| GET | `/api/api/races/{race_id}/ctf/challenge` | 获取赛事CTF题目列表 | `get_race_ctf_challenge()` |
| GET | `/api/api/races/{race_id}/dynamic?page=1&page_size=8&is_ctf=true` | 获取队伍CTF动态 | `get_team_ctf_dynamic()` |

## 九、理论考试专属接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/races/{race_id}/theoretical_info` | 获取理论试卷信息 | `get_race_theoretical_info()` |
| GET | `/api/api/races/{race_id}/theoretical/challenge?page=1&page_size=100` | 获取理论考试题目 | `get_theoretical_questions()` |
| GET | `/api/api/races/{race_id}/record_answer` | 开始理论考试 | `start_theoretical_exam()` |
| POST | `/api/api/races/{race_id}/record_submissions` | 提交理论考试答案 | `submit_theoretical_answer()` |
| GET | `/api/api/solves/{record_id}` | 获取理论考试成绩 | `get_theoretical_result()` |
| GET | `/api/api/races/{race_id}/team_theoretical` | 获取队伍理论成绩 | `get_team_theoretical()` |

## 十、靶场专属接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/races/{race_id}/target_team_info` | 获取靶场团队信息 | `get_target_team_info()` |
| GET | `/api/api/races/{race_id}/target/challenge?page={page}&page_size={page_size}` | 获取靶场题目列表 | `get_target_challenges()` |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/vm` | 启动靶场虚拟机 | `start_target_vm()` |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/check` | 检测靶场任务完成状态 | `check_target_task()` |
| POST | `/api/api/races/{race_id}/target/{challenge_id}/flag` | 提交靶场FLAG | `submit_target_flag()` |
| GET | `/api/api/races/{race_id}/target_vm` | 获取靶机运行列表 | `get_target_vm_list()` |
| DELETE | `/api/api/target_vm/{vm_id}` | 销毁靶机 | `destroy_target_vm()` |
| PUT | `/api/api/target_vm/{vm_id}` | 续期靶机 | `renew_target_vm()` |

## 十一、反作弊监控接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/repeat_user/{race_id}?page={page}&page_size={page_size}` | 获取赛事反作弊预警信息 | `get_repeat_user()` |

## 十二、赛事各类排行榜接口
| 请求方法 | 完整接口路径 | 功能 | 对应代码方法 |
|----------|--------------|------|--------------|
| GET | `/api/api/races/{race_id}/score_leaderboard?page={page}&page_size={page_size}` | 赛事积分榜 | `get_score_leaderboard()` |
| GET | `/api/api/races/{race_id}/solving_leaderboard?page={page}&page_size={page_size}` | 解题榜单 | `get_solving_leaderboard()` |
| GET | `/api/api/races/{race_id}/question_leaderboard?page={page}&page_size={page_size}` | 题目榜单 | `get_question_leaderboard()` |
| GET | `/api/api/races/{race_id}/individual_leaderboard?page={page}&page_size={page_size}` | 个人榜单 | `get_individual_leaderboard()` |
| GET | `/api/api/races/{race_id}/theory_leaderboard?page={page}&page_size={page_size}` | 理论榜单 | `get_theory_leaderboard()` |
| GET | `/api/api/races/{race_id}/target_leaderboard?page={page}&page_size={page_size}` | 靶场榜单 | `get_target_leaderboard()` |
| GET | `/api/api/races/{race_id}/overall_leaderboard?page={page}&page_size={page_size}` | 竞赛总榜单 | `get_overall_leaderboard()` |