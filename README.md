# Empty Box：和 Load 自由对话（LLM Chat Mod）

给《Empty Box：空盒子》做的非官方同人 Mod：在游戏里随时打开对话框，和 Load 自由聊天。
对话由你自己配置的 LLM（默认 DeepSeek，Anthropic Messages 兼容接口）实时生成，不是预设台词。

> **This is an unofficial fan mod. Empty Box and its characters belong to their original
> creators. This repository contains no game art, script, or other copyrighted game assets.**

---

## 功能

- 默认只有在真结局门口选择「留在囚禁线」后，才会出现入口；其他线路不显示
- 主菜单 / 游戏内右上角「◈ 和 Load 说话」，或按 **F9** 打开
- 记得最近 30 句游戏剧情，作为聊天上下文；这份记忆会跨重启保留
- 可选：读取 `game/llm/lore.txt` 作为长期剧情记忆（见下文）
- 读取游戏本体记录（第一次打开时间、存档、路线、结局标记）作为“元信息”
- 每条消息旁边有「复制」，底栏可「复制全部」；「记忆」按钮能查看 Load 当前读到的游戏对话
- 由模型自己判断情绪并切换表情（平静 / 微笑 / 害羞开心 / 担心 / 生气）
- 流式回复；聊天记录自动保存，可清空
- 纯新增文件：不改游戏原脚本、不改存档、不影响剧情分支

---

## 安装

1. 安装 Ren'Py 游戏《Empty Box：空盒子》（本 Mod 针对 1.0.3 / Ren'Py 8.3 测试）。
2. 把 `game/zz_llm_chat.rpy` 和整个 `game/llm/` 文件夹复制到游戏的 `game/` 目录。
3. 把 `llm_config.example.json` 复制为 `game/llm_config.json`，填入你的 API Key。
4. 启动游戏。首次启动会生成 `zz_llm_chat.rpyc`，正常。

目录结构应该是：

```
EmptyBox/
└─ game/
   ├─ zz_llm_chat.rpy
   ├─ llm_config.json
   └─ llm/
      ├─ panel.png
      ├─ bubble_*.png
      ├─ button*.png
      ├─ chip.png / input.png / dot.png
      └─ portrait_placeholder.png
```

---

## 立绘说明（重要）

本仓库 **不包含** 游戏立绘 `portrait_*.png`——那是从游戏里提取的版权素材，
已经写进 `.gitignore`，请不要提交或分发。

**正常情况下你不需要做任何事**：Mod 会在运行时直接从你自己游戏里的
`game/images.rpa` 读取 Load 的立绘，按比例裁出「头部 + 上半身」显示，
不写任何文件、不复制素材。用的是玩家自己买的游戏里的图，仓库里一张都没有。

查找顺序：

1. `game/llm/portrait_<表情>.png`（你自己提取/替换的，优先）
2. 游戏自己的 `images/chars/load/front/<表情>.png`（自动裁剪，默认走这条）
3. `game/llm/portrait_placeholder.png`（紫色剪影占位图，实在读不到游戏图时用）

如果你**想换成立绘之外的图**（比如自己画的），仍然可以用脚本或手动放图：

```bash
pip install pillow
python tools/extract_portraits.py --game-dir "D:\Games\EmptyBox-v1.0.3-win"
```

脚本会读取你自己游戏里的 `game/images.rpa`，生成 5 张 `game/llm/portrait_*.png`。
**这些图片仅限本地个人使用，不要提交到仓库、不要随 Mod 分发。**

---

## 剧情记忆（可选）

默认只记得最近 30 句游戏对话。如果你想让 Load 记得更早的剧情，可以自己写一份摘要：

1. 把 `game/llm/lore.example.txt` 复制为 `game/llm/lore.txt`
2. 在 `lore.txt` 里写剧情摘要，建议 1000~3000 字
3. 重启游戏，或打开聊天界面 →「记忆」→「重载摘要」

`lore.txt` 会作为“长期剧情记忆”注入 system prompt，**每次请求都会发给 API**。
它已加入 `.gitignore`，不会随仓库分发；请不要把含剧透/版权内容的摘要提交到公开仓库。

不写也没关系，Mod 仍然会使用最近 30 句游戏对话和最近 24 条聊天记录。

---

## 配置（`game/llm_config.json`）

```json
{
  "base_url": "https://api.deepseek.com/anthropic",
  "api_key": "在这里填你的 Key",
  "model": "DeepSeek-V4-Flash",
  "max_tokens": 600,
  "temperature": 0.75,
  "timeout": 120,
  "disable_thinking": true,
  "meta": true,
  "meta_profile": false,
  "include_full_path": false,
  "use_playername": true,
  "require_prison_route": true,
  "meta_private": false
}
```

| 字段 | 说明 |
| --- | --- |
| `base_url` | Anthropic Messages 兼容端点，**不要**带 `/v1/messages` |
| `api_key` | 你的密钥，仅保存在本地 |
| `model` | 模型名，可换其他兼容模型 |
| `max_tokens` | 单次回复上限 |
| `temperature` | 0~1.5；越高越发散，0.6~0.8 更稳、更少空泛抒情 |
| `timeout` | 请求超时（秒） |
| `disable_thinking` | 关闭推理过程，回复更快；接口不支持就设 `false` |
| `meta` | 是否读取游戏记录（时间、存档、路线、解锁结局）作为“元信息” |
| `meta_profile` | 是否发送游戏内偏好（生日、动物、颜色等），默认 `false` |
| `include_full_path` | 是否发送完整游戏路径，默认 `false`，只发送文件夹名 |
| `use_playername` | 是否把游戏内名字发给 API，默认 `true`；介意就设 `false` |
| `require_prison_route` | 默认 `true`：只有选择留在囚禁线后才显示入口；测试时可设 `false` |
| `meta_private` | 默认 `false`；打开后才发送系统用户名、`full_name`、`first_sex_time` |

也支持环境变量 `ANTHROPIC_API_KEY` / `ANTHROPIC_BASE_URL` / `ANTHROPIC_MODEL`
（配置文件里的值优先，环境变量只补空字段）。

---

## 使用

- 主菜单 / 游戏内右上角按钮，或 **F9** 开关
- 输入框支持中文输入法；**Enter** 发送，**Esc** 关闭
- 每条消息旁的「复制」复制这一条；底栏「复制全部」复制整段聊天
- 「记忆」打开记忆查看器，可以看到 Load 当前读到的游戏对话；里面可以「复制记忆」「清空记忆」「重载摘要」
- 「清空记录」只清空聊天历史，不清空游戏剧情记忆
- 表情由模型在回复第一行输出 `[mood:normal|smile|shy_happy|worry|angry]` 决定；模型忘了写时退回关键词判断

Mod 还会读取游戏本体已有的记录，作为 Load 的“元信息”：

- 现实时间、本次打开游戏的时间、本次玩了多久
- 游戏自己的 `persistent.first_launch_time`（第一次打开游戏的时间）
- 累计启动次数、累计游玩时长（由 Mod 自己记录）
- 「你上次见到她」：取上次退出、上次启动、上次聊天、上次存档里最晚的一个
  （只看存档会把她“来了但没存档”的那次漏掉）
- 存档数量、最早/最近存档时间
- 游戏内计数（第几周、喜欢/爱的累计次数、问答得分等）和 L 的固定资料；这些会作为“优先调取”的事实写进 prompt
- `persistent.prison_route` / `in_normal_route` 和三个结局解锁标记
- 游戏版本、Ren'Py 版本、游戏文件夹名（默认不发完整路径）

这些信息会写进 system prompt，让 Load 能说“你今天又来了”“你已经玩了十天”之类的话。
不想发送就设 `"meta": false`。

聊天记录、游戏记忆和调试日志：

```
%APPDATA%\RenPy\EmptyBox-itch\llm_chat_history.json
%APPDATA%\RenPy\EmptyBox-itch\llm_game_lines.json
%APPDATA%\RenPy\EmptyBox-itch\llm_debug.log
```

（如果游戏使用便携存档，则在 `game/saves/` 下。）

---

## 隐私说明

每次发送消息时，Mod 会把下面这些内容发给你配置的 API（默认 DeepSeek）：

- 人设 system prompt
- 玩家在游戏里的名字（如果有，默认发送；`use_playername: false` 可关闭）
- 最近 30 句游戏内对话
- 你们的聊天记录
- 如果你放了 `game/llm/lore.txt`，它的内容也会被发送
- 游戏记录元信息：时间、存档时间、路线标记、结局解锁标记、版本号、文件夹名（完整路径默认不发；`meta_profile` 默认关闭）
- 游戏内计数：`week`、`daily_count`、`load_likes`、`load_love`、`quiz_score` 等（游戏本体自己记的数值）
- L 的固定资料：喜欢的书/动物/食物/水果/运动/天气、愿望、全名（第四周目问答里的答案）
- **只有 `meta_private: true` 才发送**：系统用户名、`full_name`、`first_sex_time`、`load_sex`。这些是隐私字段，默认关闭。

**不会**发送存档文件、游戏脚本或电脑上的其他文件。
不要在聊天框里输入密码、密钥等敏感信息。

---

## 卸载

删除以下文件即可，原游戏文件不受影响：

```
game/zz_llm_chat.rpy
game/zz_llm_chat.rpyc
game/llm/
game/llm_config.json
```

可选：删除 `%APPDATA%\RenPy\EmptyBox-itch\llm_chat_history.json`、`llm_game_lines.json` 和 `llm_debug.log`。

---

## 文件说明

| 文件 | 说明 | 许可证 |
| --- | --- | --- |
| `game/zz_llm_chat.rpy` | Mod 主体代码 | MIT |
| `game/llm/*.png`（除 portrait_*） | 本项目生成的界面素材 | MIT |
| `game/llm/portrait_placeholder.png` | 本项目画的占位立绘 | MIT |
| `game/llm/portrait_*.png` | **从游戏提取，不包含在仓库** | 版权归原作者 |
| `game/llm/lore.example.txt` | 剧情摘要模板（不含剧情） | MIT |
| `game/llm/lore.txt` | **玩家自己写的摘要，不包含在仓库** | 玩家自担 |
| `llm_config.example.json` | 配置模板（不含 Key） | MIT |
| `tools/extract_portraits.py` | 从玩家自己的游戏副本提取立绘 | MIT |
| `README.md` | 本文档 | CC BY 4.0 |

---

## License

代码和本项目原创的 UI 素材以 **MIT License** 发布，见 `LICENSE`。
该许可证 **不** 授予任何《Empty Box》游戏本体、角色、立绘、脚本、字体等素材的权利。

## Disclaimer

- 非官方同人作品，与《Empty Box》原作者/发行方无关。
- 请支持正版；本 Mod 不包含、也不分发任何游戏资源。
- 对话由第三方 LLM 生成，可能 OOC；API 费用由使用者承担。
