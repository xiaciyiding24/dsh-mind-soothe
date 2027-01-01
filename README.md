# dsh-mind-soothe

**Project links / 项目入口**: [Star this repository / 点 Star](https://github.com/xiaciyiding24/dsh-mind-soothe/stargazers) · [Download release package / 下载插件包](https://github.com/xiaciyiding24/dsh-mind-soothe/releases/download/v0.1.0/dsh-mind-soothe-0.1.0.tgz) · [Release notes / 版本说明](https://github.com/xiaciyiding24/dsh-mind-soothe/releases/tag/v0.1.0)


Assesses emotional state with CBT, mindfulness, positive psychology and motivational interviewing, then runs a four-stage supportive conversation with four-tier crisis referral.

以 CBT、正念、积极心理学与动机式访谈评估情绪，四阶疏导陪伴并做四级危机转介。

For DeepSeek Harness · 适用于 DeepSeek Harness（技能插件 / skill plugin）。

## What it does · 能做什么

The plugin registers one agent skill, `mind-soothe`, with 4 workflows:

本插件注册一个 agent 技能 `mind-soothe`，内含 4 条工作流：

| Flow · 流程 | What it does · 做什么 |
|---|---|
| Assess 评估 | 11 emotion types, 1-10 intensity, 10 cognitive distortions, 8 psychological needs. 11 类情绪、强度分级、认知扭曲与心理需求识别 · Local stdlib scripts; no external upload |
| Attend 共情 | Reflective listening, unconditional acceptance, six contextual fallback scripts. 反映式倾听、无条件接纳、6 套场景化兜底话术 · Never argues, never preaches |
| Anticipate 推演 | Seven-phase conversation model predicts the next utterances and prepares interventions. 7 阶段模型预判后续表达并准备疏导方案 · Closes automatically after long exchanges |
| Rebuild 重建 | Emotion labeling → cognitive restructuring → behavioral activation → meaning reconstruction. 情绪命名→认知重构→行为激活→意义重建 · Crisis tier escalates to 12356 helpline |

## Design rules · 设计原则

- Mood before task: validate first, never argue or diagnose. 先处理心情再处理事情，绝不反驳、不诊断、不开药。
- Crisis first: self-harm/harm-to-others signals pause all routines and route to professional help. 安全最高优先级，危机信号立即转介 12356。
- No stock preachiness: a banned-phrase list blocks phrases like 「振作起来」「看开点」. 禁止词表拦截说教话术。
- Not a substitute for professional treatment; no data leaves the machine. 不替代专业心理治疗，对话数据不上传。

## Plugin build optimizations · 本次插件化优化

- DSH tool mapping: file, search, shell, web and scheduling operations are routed to the harness tools in `references/dsh-integration.md`. 工具映射：文件、检索、命令行、网页与定时任务统一走 DSH 工具（见 `references/dsh-integration.md`）。
- Environment probe: `scripts/dsh_probe.py` checks Python, required scripts and output writability before a run, and prints a degradation hint as JSON. 环境探测：运行前检查 Python、关键脚本与输出目录可写性，并以 JSON 给出降级提示。
- Fixed output root `心绪陪伴/` with an `index.md` catalog, plus a declared degradation matrix for unreachable sources. 固定输出根目录 `心绪陪伴/` 与 `index.md` 索引，并为不可达数据源声明降级矩阵。
- Bilingual market metadata (`locale/en.json`, `locale/zh.json`), detail pages and preview artwork. 中英双语市场元数据、详情页与配图。

## Install · 安装

In DSH: open the plugin market and install **dsh-mind-soothe**, or run:

```bash
dsh plugin add dsh-mind-soothe
```

Requires DSH ≥ 0.3.0-rc.4 and Python 3.9+ for the bundled optional scripts (standard library only). No API keys, no runtime dependencies, no build scripts.

需要 DSH ≥ 0.3.0-rc.4；可选脚本需 Python 3.9+（仅标准库）。零配置、无 API Key、无运行时依赖、无构建脚本。

## Use · 使用

Just ask · 直接对 agent 说：

- 「最近工作压力好大，撑不住了」 → Assess → empathic response → grounding · 评估→共情→稳定化
- 「我总是把事情想得特别糟」 → Cognitive-distortion identification and restructuring · 认知扭曲识别与重构
- 「睡不着，脑子里停不下来」 → Sleep and mindfulness companion module · 失眠陪伴与正念
- 「帮我预判一下她会怎么回」 → Conversation trajectory prediction · 话术推演
- 「我觉得活着没意思」 → Crisis tier and 12356 referral · 危机分级与专业转介

The skill is also model-invocable: it loads automatically when your request matches its triggers. 技能同样可被模型自动调用：命中触发词时自动加载。

## Output · 落盘

All artifacts land in `心绪陪伴/` inside your workspace · 所有产出写入工作区 `心绪陪伴/`：

```
心绪陪伴/
├── .config.json        # optional tracking preferences · 可选追踪偏好
├── sessions/           # optional local session notes · 可选本地会话记录
├── plans/              # four-stage relief plans · 四阶疏导计划
└── index.md            # index of everything · 全部产出索引
```

## Structure · 仓库结构

```
index.js                       # cordis bundle entry: skill provider · 技能 provider 入口
cordis.patch.yml               # bundle layer declaration
skills/mind-soothe/    # SKILL.md + references/ + scripts/ + templates/
locale/{en,zh}.json            # market display metadata · 市场展示元数据
docs/                          # detail page + preview artwork · 详情页与配图
assets/                        # raster icon + light/dark preview PNG
screenshots.json               # storefront screenshots · 市场截图声明
icon.svg                       # plugin icon · 插件图标
```

## License

MIT © mind-soothe authors

[![](https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white)](https://github.com/deepseek-ai/deepseek-harness)
