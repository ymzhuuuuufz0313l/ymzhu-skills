# 设计系统 Tokens（配色/字体/标志性组件）

> 所有页面使用同一套颜色和字体。首页专用样式限定在首页。布局及交互见 [组件](components.md)。

## 配色

| 角色 | 浅色 | 深色（prefers-color-scheme） |
|------|------|------|
| 页面底 bg | `#f4f1ea` 暖纸 | `#0e1420` |
| 卡片 surface | `#fffdf7` | `#161f31` |
| 正文 text | `#1c2534` | `#e9e5d9` |
| 次要 muted | `#5b6675`（10-21 提对比至 5.2:1） | `#9aa4b5` |
| 强调 accent（琥珀） | `#b45309` | `#f0a137` |
| 柔和强调 accent-soft | `#f7e8d4` | `#3a2f1a` |
| 警告 warn | `#8a5305` | `#eab308` |
| 边线 line | `#ddd6c8` | `#2b3852` |
| hero 深底 ink | `#0d1526` → `#131f38` 渐变 | 同左 |
| 阴影 | `0 12px 32px rgba(28,37,52,0.10)` | `rgba(0,0,0,0.45)` |

## 字体

```html
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@600;900&display=swap" rel="stylesheet">
```

- **展示标题**：`"Noto Serif SC", serif`，900 粗，大字号 clamp(36px, 4.1vw, 56px)
- **标签/数字/代码**：`"IBM Plex Mono", monospace`（kicker 加 `letter-spacing: .09em`）
- **正文**用系统 CJK 栈（PingFang SC / Microsoft YaHei），表格数字采用 `font-variant-numeric: tabular-nums`。

## 首屏与正文

- **首页标题区**　`.hero` 用 110° 墨蓝渐变，叠 40px 细网格。动效模式在主题示意后方加低亮度琥珀色径向光晕，避开标题和导语。
- **正文纸底**　首页下半部和所有内页共用 `body` 的 `--bg`。浅色用暖纸 `#f4f1ea`，深色跟随系统切到 `#0e1420`。动效模式在纸底叠更淡的 32px 网格与细颗粒，保持文字清晰。
- **过渡时间**　全站共用 `--t-fast: .12s`、`--t-med: .18s`、`--t-slow: .28s`。
- **静态模式**　基础底色由主题样式提供。静态模式保留墨蓝渐变、静止网格和正文底色，省去光晕与正文纹理。系统设置为减少动态效果时，默认采用静态模式。

## 标题与尺寸

- **首页标题**　标题前的型号或关键词用 `.thin`、IBM Plex Mono 600、琥珀 `#f0a137`，主标题用暖白 `#fffdf7`、Noto Serif SC 900、行高 1.32。上方一行等宽小字只放有用的项目、版本、日期。
- **页面宽度**　`.shell` 最宽 1180px，桌面左右边距 `clamp(20px, 5.5vw, 86px)`。顶部导航桌面高 66px，窄屏 58px。首页目录与图解区宽度比约 1.68∶1。
- **正文**　暖纸底，章节标题 `clamp(31px, 3.1vw, 44px)`，二级标题 `clamp(23px, 2.1vw, 29px)`，前置细横线。导语 17px 次色，正文 16px、行高 1.93，段落最长 46em。图表使用浅色面板和细边线，链接深青 `#0e7490`，深色下沿用原站变量。
- **重点信息**　首页概览栏横跨首屏与正文的交界，数字用等宽字，短标签写明指标范围和必要的分母。正文中的必要术语沿用 `--chip`。避免反复使用大面积高亮和同级卡片。

<!-- ymzhu 2026-12-25 10:31 -->
