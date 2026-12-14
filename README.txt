# ms-swift-local-llm

Author: Steel
Works with: Doubao, Doubao Work (work-task mode), DeepSeek Harness

A DeepSeek Harness (DSH) skill for running ms-swift (ModelScope Swift) locally: environment checks, installation, inference, fine-tuning, quantization, deployment, evaluation, and troubleshooting on Linux and Windows single-machine setups.

## Disclaimer

This project is an unofficial third-party extension. It is not affiliated with, sponsored, certified, or endorsed by ByteDance, Doubao, or Doubao Work. The names "Doubao", "Doubao Work", and related marks are the property of their respective owners. This project describes technical compatibility only, subject to compliance with applicable service terms and laws.

## Compatibility

- DeepSeek Harness (DSH): install this directory as a native skill (see Installation).
- Doubao, and the work-task mode of Doubao Work: extract the archive and import the skill folder (`SKILL.md`, `scripts/`, `references/`) as a user skill; refresh the skill list or start a new chat if it is not picked up.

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

ms-swift, ModelScope, Qwen, DeepSeek, GLM, vLLM, SGLang and other third-party names are trademarks or products of their respective owners. This repository does not include their software or permissions; their own licenses and terms apply.

---

## 中文补充

兼容平台：豆包（Doubao）、豆包工作（Doubao Work）的工作任务模式、DeepSeek Harness（DSH）。DSH 按原生技能安装；豆包与豆包工作的工作任务模式先解压，再以技能文件夹导入（SKILL.md + scripts/ + references/）。

免责声明：本项目是第三方非官方扩展，与字节跳动、豆包或豆包工作不存在隶属、赞助、认证或背书关系；“豆包”“豆包工作” 及相关标识归各自权利人所有。本项目仅在遵守相关服务协议和适用法律的前提下，说明技术兼容性。

DSH 技能 `ms-swift-local-llm`，用于在 Linux / Windows 单机上使用 ms-swift（ModelScope Swift）完成本地大模型部署、推理、微调、量化、导出、评测与故障排查。

目录内容：

- `SKILL.md`：技能定义、决策树、命令与警告
- `references/`：命令参数速查、数据集格式、按症状排查
- `scripts/check_env.py`：环境检查（Python / torch / CUDA / GPU / ms-swift）
- `scripts/build_dataset.py`：把 CSV / JSON / JSONL 数据转成 ms-swift 的 `messages` JSONL
- `LICENSE` / `NOTICE`：GPL-3.0 许可证全文与版权声明

安装：把整个目录复制到 `%USERPROFILE%\.dsh\skills\ms-swift-local-llm`（或 `$DSH_HOME/skills/ms-swift-local-llm`），重启或刷新 DSH 技能目录后生效。目录名和文件结构不要改。

辅助脚本只用标准库，只做本地检查或数据转换，不联网；`build_dataset.py` 需要 Python 3.10+。安装 ms-swift、下载模型、训练所需依赖与硬件见 `SKILL.md`。

许可：GNU General Public License v3.0（GPL-3.0-only），见 `LICENSE`；版权归 Steel 所有（© 2026 Steel）。分发修改版时须沿用同一许可证并提供对应源码。文中出现的第三方产品名与商标归各自权利人，本仓库不包含其软件或授权。
