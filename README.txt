# ms-swift-local-llm

Author: Steel

An unofficial community skill. It follows the common `SKILL.md` skill-folder layout and is designed for DeepSeek Harness (DSH), Doubao, and the work-task mode of Doubao Work. It is not affiliated with, sponsored, certified, or endorsed by ByteDance, Doubao, or Doubao Work.

A DeepSeek Harness (DSH) skill for running ms-swift (ModelScope Swift) locally: environment checks, installation, inference, fine-tuning, quantization, deployment, evaluation, and troubleshooting on Linux and Windows single-machine setups.

## Disclaimer

"ByteDance", "Doubao", "Doubao Work", and related marks are the property of their respective owners. This project describes technical compatibility only, subject to compliance with applicable service terms and laws.

## Compatibility

- DeepSeek Harness (DSH): installed and loaded in the local DSH desktop environment (2026-12-15); helper scripts executed successfully. Install as a native skill (see Installation).
- Doubao, and the work-task mode of Doubao Work: designed for the common `SKILL.md` + `scripts/` + `references/` skill-folder layout. Not yet verified in a live Doubao client. The client import entry and skill behavior may change between versions; this is not a guarantee that a particular build accepts the folder.

Compatibility here refers only to the skill-folder layout. This project does not modify clients, bypass permissions, authentication or review, access private APIs, or share login sessions. A GitHub repository is not a marketplace listing; an official marketplace listing would be a separate process subject to the platform's developer, review, privacy and licensing rules.

## What it covers

- Environment check and installation of ms-swift
- `swift infer` for chatting and batch inference (text, image, video)
- `swift sft` / `swift train` for LoRA / QLoRA and full fine-tuning with custom datasets
- `swift deploy` for an OpenAI-compatible API (vLLM / SGLang backends where available)
- `swift export` for merging adapters, quantization, and pushing models
- `swift eval` for benchmarks
- Symptom-based troubleshooting: OOM, download failures, dataset format errors, Windows issues

## Contents

| Path | Purpose |
|---|---|
| `SKILL.md` | The skill definition: decision tree, commands, workflows, and warnings |
| `references/commands.md` | Command and argument reference |
| `references/dataset-formats.md` | Dataset formats accepted by ms-swift |
| `references/troubleshooting.md` | Symptom-based troubleshooting |
| `scripts/check_env.py` | Python / torch / CUDA / GPU / ms-swift environment check |
| `scripts/build_dataset.py` | Convert CSV / JSON / JSONL data to ms-swift `messages` JSONL |
| `LICENSE` | GNU General Public License v3.0 full text |
| `NOTICE` | Attribution notice |

## Installation

1. Copy this directory into your DSH skills directory:
   - Windows: `%USERPROFILE%\.dsh\skills\ms-swift-local-llm`
   - Linux / macOS: `$DSH_HOME/skills/ms-swift-local-llm` (default `~/.dsh/skills/ms-swift-local-llm`)
2. Restart DSH or reload its skill catalog so the new skill is picked up.

The skill loads its `SKILL.md` by name; keep the directory name and file layout unchanged.

For Doubao and the work-task mode of Doubao Work: extract the archive and import the skill folder through the client's local skill import entry, if the client version provides it. Refresh the skill list or start a new chat if it is not picked up.

## Usage

Invoke it by name or ask an ms-swift question. Example prompts:

- "Use ms-swift-local-llm to check whether this machine can fine-tune a 4B model."
- "Convert my CSV Q/A data and write a LoRA SFT command for a 4B model."
- "After training, merge the adapter and deploy an OpenAI-compatible API."

The helper scripts are standard-library Python and only inspect the environment or convert local files; they make no network calls. Python 3.10+ is required for `build_dataset.py` as written.

Installing ms-swift itself, downloading models, and training require the tool-specific dependencies and hardware described in `SKILL.md`.

## License

GNU General Public License v3.0 (GPL-3.0-only) — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

Copyright (C) 2026 Steel.

You may use, modify and redistribute this work. If you distribute a modified version, you must release it under the same license and provide the corresponding source.

ms-swift, ModelScope, Qwen, DeepSeek, GLM, vLLM, SGLang and other third-party names are trademarks or products of their respective owners. This repository does not include their source code or permissions; their own licenses and terms apply.

This repository does not include ms-swift's source code. ms-swift (ModelScope Swift) is licensed under Apache-2.0 by its authors; the command references here are a condensed practical summary for using the CLI. Upstream code and documentation remain under their own licenses and notices.

---

## 中文补充

兼容状态：

- DeepSeek Harness（DSH）：已在本地 DSH 桌面环境安装并加载（2026-12-15），辅助脚本实测可运行；按原生技能安装。
- 豆包、豆包工作（Doubao Work）的工作任务模式：按常见技能文件夹结构（SKILL.md + scripts/ + references/）做结构适配，尚未在对应客户端实测；客户端导入入口与行为可能随版本变化，不保证某一版本可用。

本项目只打包本地技能文件夹：不修改客户端，不绕过权限、认证或审核，不访问私有接口，不共享登录态。GitHub 开源与官方市场上架是两种分发场景；官方市场上架需另行满足平台的开发者、审核、隐私与许可要求。

免责声明：本项目是第三方非官方扩展，与字节跳动、豆包或豆包工作不存在隶属、赞助、认证或背书关系；“豆包”“豆包工作” 及相关标识归各自权利人所有。本项目仅在遵守相关服务协议和适用法律的前提下，说明技术兼容性。

DSH 技能 `ms-swift-local-llm`，用于在 Linux / Windows 单机上使用 ms-swift（ModelScope Swift）完成本地大模型部署、推理、微调、量化、导出、评测与故障排查。

目录内容：

- `SKILL.md`：技能定义、决策树、命令与警告
- `references/`：命令参数速查、数据集格式、按症状排查
- `scripts/check_env.py`：环境检查（Python / torch / CUDA / GPU / ms-swift）
- `scripts/build_dataset.py`：把 CSV / JSON / JSONL 数据转成 ms-swift 的 `messages` JSONL
- `LICENSE` / `NOTICE`：GPL-3.0 许可证全文与版权声明

安装：DSH 把整个目录复制到 `%USERPROFILE%\.dsh\skills\ms-swift-local-llm`（或 `$DSH_HOME/skills/ms-swift-local-llm`），重启或刷新 DSH 技能目录后生效；豆包 / 豆包工作的工作任务模式：解压后通过客户端提供的本地技能导入入口导入技能文件夹（若该版本提供）。目录名和文件结构不要改。

辅助脚本只用标准库，只做本地检查或数据转换，不联网；`build_dataset.py` 需要 Python 3.10+。安装 ms-swift、下载模型、训练所需依赖与硬件见 `SKILL.md`。

许可：GNU General Public License v3.0（GPL-3.0-only），见 `LICENSE`；版权归 Steel 所有（© 2026 Steel）。分发修改版时须沿用同一许可证并提供对应源码。文中出现的第三方产品名与商标归各自权利人，本仓库不包含其源码或授权；ms-swift 本身以 Apache-2.0 许可发布，上游代码与文档仍适用其原许可证与声明。
