<div align="center">

# astrbot_plugin_mohoyo_cos

<a href="https://cloud.astrbot.app/plugin/Cvandia/astrbot_plugin_mohoyo_cos">
<img src="https://count.getloli.com/get/@astrbot_plugin_mohoyo_cos?theme=booru-lewd"></a>

_⭐基于AstrBot获取米游社社区cos照片的插件项目⭐_

<a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/python-3.12+-blue"></a>
<a href="https://qm.qq.com/q/SL6m4KdFe4">
    <img src="https://img.shields.io/badge/QQ-1141538825-yellow"></a>
<a href="https://github.com/Cvandia/astrbot_plugin_mohoyo_cos/blob/master/LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue"></a>
<a href="https://github.com/AstrBotDevs/AstrBot">
    <img src="https://img.shields.io/badge/AstrBot-4.29.1+-red"></a>

**中文简体**

</div>

---

## 📝 介绍

基于 AstrBot 的米游社 COS 图片插件，支持原神、崩坏3、崩坏2、星穹铁道、大别野和绝区零，提供榜单、搜索、下载、每日推送及 LLM 工具。

## 💿 安装

需要 Python 3.12+ 和 AstrBot 4.29.1+。在 AstrBot 插件管理中通过本仓库链接安装，或将仓库放入 `astrbot/data/plugins/astrbot_plugin_mohoyo_cos`，安装 `requirements.txt` 后重载插件。

## 🚀 使用

输入 `/coshelp` 查看帮助；配置在 AstrBot 管理面板中编辑。

| 功能 | 示例 | 权限 |
| --- | --- | --- |
| 热门 / 最新 | `/热门cos 原神 x3`、`/最新cos 崩铁 2` | 所有人 |
| 日榜 / 周榜 / 月榜 | `/周榜cos 大别野 x3` | 所有人 |
| 精品 | `/精品cos 绝区零 x2` | 所有人 |
| 搜索 | `/搜索cos 原神 "甘雨 cosplay" x2` | 所有人 |
| 兼容旧搜索 | `/hoyocos 钟离 2`、`/hoyocos 崩铁流萤 1` | 所有人 |
| 下载 | `/下载cos 原神`（别名：`保存cos`、`cos保存`） | 管理员 |
| 开启 / 关闭每日推送 | `/开启每日推送 原神 08:30`、`/关闭每日推送 原神` | 群内管理员 |
| 查看推送 | `/查看本群推送`（别名：`查看推送`、`查看订阅`） | 所有人 |
| 帮助 | `/coshelp` | 所有人 |

榜单和搜索支持 `coser`、`cos图` 后缀，数量可写为 `3`、`x3`、`X3` 或 `*3`，超过上限时截断。游戏参数需以空格分隔；榜单、搜索、下载和订阅管理也可省略 `/`。

管理员指 AstrBot 管理员；OneBot 风格事件还识别群主和群管理员，其他适配器需配置 AstrBot 管理员。

每日推送支持原神、大别野、星穹铁道和绝区零，默认北京时间；星穹铁道或绝区零日榜暂无图片时改用热门并标明来源。订阅按会话保存，重载后恢复；平台离线或发送失败不会补发。

启用 LLM 并允许 `get_cos_pic` 工具后，可用自然语言请求图片。精品接口可能返回 404；图片版权归原作者所有。

## ⚙️ 配置

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `cos_max` | `10` | 每次最多发送的图片数，范围 1–100 |
| `cos_cd` | `10` | 每个平台实例中每位用户的冷却秒数，`0` 关闭 |
| `cos_forward_msg` | `false` | 查询图片使用合并转发，需适配器支持 AstrBot `Nodes` |
| `cos_delay` | `0.5` | 查询逐张发送的间隔秒数 |
| `cos_timeout` | `20` | HTTP 请求超时秒数 |
| `cos_path` | 空 | 下载目录；空值使用插件数据目录下的 `images` |
| `cos_timezone` | `Asia/Shanghai` | 每日推送的 IANA 时区，修改后重载插件 |

默认数据目录为 `data/plugin_data/astrbot_plugin_mohoyo_cos`，订阅保存在 `subscriptions.json`。

## 📦 升级与开发

从 1.x 升级时保留 `/hoyocos`、`/coshelp` 和 `get_cos_pic`；旧 `timeout` 在未设置 `cos_timeout` 时作为回退。建议先保存旧配置；旧 `Search`、`Rank` 接口已由 `HoyoClient` 替代。

GitHub Actions 在 push、PR 和手动触发时运行 Ruff 与 Python 3.12、3.13、3.14 测试。更新记录见 [更新日志](changelog.md)。

## 💝 特别鸣谢

- [x] [AstrBot](https://github.com/AstrBotDevs/AstrBot): 本项目的基础，非常好用的基于LLM聊天的机器人框架。
- [x] [@qxdn](https://github.com/qxdn):感谢qxdn的[博客文章](https://qianxu.run/2021/11/12/mihoyo-bbs-crawler/)

- [x] [nonebot-plugin-genshin-cos](https://github.com/Cvandia/nonebot-plugin-genshin-cos)：本次重构参考的取图、下载与冷却实现。

### 感谢以下开发者

<a href="https://github.com/Cvandia/astrbot_plugin_mohoyo_cos/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Cvandia/astrbot_plugin_mohoyo_cos&max=100" alt="contributors" />
</a>

# 支持

[帮助文档](https://docs.astrbot.app/) · [问题反馈](https://github.com/Cvandia/astrbot_plugin_mohoyo_cos/issues) · [更新日志](changelog.md)

MIT，见 [LICENSE](LICENSE)。参考实现版本 `4455879705e63f716b9b2049442a5a24eb989e83`，复用部分的原始许可保留在 [LICENSE.reference](LICENSE.reference)。
