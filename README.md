# baobao-city-promo · 圆弧城市宣传片 Skill

> 输入城市名，自动出片。把一座城装进一个圆里。

一个自研的 Agent Skill：给定城市配置，自动完成选景策划、30 景首帧提示词、
逐镜图生视频、四章结构组装、封面与发布包生成。适用于城市/地区宣传片、文旅短片、
非遗美食快闪片。

## 成片规格

- 1920×1080 / 25fps / 约 32 秒
- 节奏：普通镜 0.92s、美食镜 1.12s、章节卡 0.9s、介绍段 3.6s、结尾 2.2s
- 响度：-15 ~ -16.7 LUFS，真峰值 ≤ -1.5 dBTP（AAC 重编码留余量）
- 视觉：每镜极端微距圆顶特写 + 上半幅纯色跳色背景 + 顶部宽字距标签字 + 4 帧弧面接力溶解

## 目录结构

```
.
├── SKILL.md                          # Agent 入口：完整工作流与定版参数
├── scripts/
│   ├── prompts.py                    # 读城市配置，生成 30 条首帧 + 30 条动态镜提示词
│   ├── assemble_template.py          # 通用组装脚本（读配置 + 工作目录 + 输出路径）
│   ├── score.py                      # 原创配乐合成（笛子+古筝+弦乐+太鼓卡点）
│   ├── make_cover.py                 # 封面生成（16:9 横版 + 3:4 竖版）
│   └── fonts.py                      # 跨平台中文字体自动检测
└── templates/
    ├── city_config.example.json      # 北京版 30 景完整配置示例
    └── style_notes.md                # 明亮版 / 暗调版两种打法笔记
```

## 快速开始

### 1. 环境依赖

```bash
pip install -r requirements.txt
```

另需安装 [ffmpeg](https://ffmpeg.org/)（加入 PATH）。字体优先自动检测 Noto Serif CJK，
找不到时会用系统已有的宋体/微软雅黑/苹方等中文字体兜底。也可手动指定：

```bash
export CJK_FONT_BOLD=/path/to/NotoSerifCJK-Bold.ttc
export CJK_FONT_REGULAR=/path/to/NotoSerifCJK-Regular.ttc
```

### 2. 准备城市配置

复制 `templates/city_config.example.json`，改为你的城市：30 景 `n` 为 1–30 连续编号，
`label` 为逐镜标签字，`bg` 为纯色背景，`motion` 为英文动态描述。字段说明见配置内 `_note`。

### 3. 生成提示词

```bash
python3 scripts/prompts.py city_config.json > prompts.txt
```

按输出分别生成 30 张首帧图（16:9，归一化弧顶到约 55% 画面高度，存为 `frames/scene-XX.jpg`）
与 30 条动态镜（每条 exactly 5s，文件名含 `clip-XX`，存入 `clips/`）。

### 4. 组装成片

```bash
python3 scripts/assemble_template.py city_config.json ./workdir ./中国·北京.mp4
```

其中 `workdir/clips/` 需已放入 30 条动态镜；脚本会在该目录生成配乐与环境音中间文件。

### 5. 生成封面

```bash
python3 scripts/make_cover.py frames/scene-01.jpg 北京 "三千年建城 · 八百年建都" ./out/
```

输出 `cover_16x9.jpg` 与 `cover_3x4.jpg`。

### 6. 在 Agent 中一键使用

把本仓库作为 Skill 安装到你的 Agent（如 WorkBuddy）：将整个目录放到 skills 目录，
然后说一句「用 baobao-city-promo 做个成都的」，Agent 会按 `SKILL.md` 自动执行全流程。
动态镜受生成服务额度限制（通常每轮 6 条、每日总量上限），需分五轮生成，额度不足时分天续跑。

## 工作流概览

1. **自动策划**：按选景原则定 30 景（山河 5–7 / 文化 11–13 / 烟火 7–8 / 现代 3–4），写城市配置
2. **首帧**：30 张单图分批生成，归一化弧顶
3. **动态镜**：图生视频每轮 6 条、共五轮，逐轮验动态
4. **组装**：流式逐段写帧进 ffmpeg 管道，配乐与环境音按切点对齐
5. **封面 + 发布包**：两版封面，标题 / 文案 / 话题 / 置顶评论 / 平台版本

## 许可与声明

- 代码采用 [MIT License](LICENSE)，可自由使用、修改与商用。
- 本项目为自研实现，不依赖任何第三方仓库代码或素材。
- 30 景首帧与动态镜需调用你自有的图像/视频生成服务，**生成额度不包含在本项目内**，
  相关服务条款与费用请以所用平台为准。
- `templates/style_notes.md` 中提及的参考成片仅用于风格分析与学习，版权归各自创作者所有。

作者：baobao爱祖国
