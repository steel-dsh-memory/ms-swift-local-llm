---
name: ms-swift-local-llm
description: 使用 ms-swift（ModelScope Swift）在本地完成大模型（LLM/多模态）的部署、推理、微调、量化与运维，帮助用户解决实际落地问题。当用户提到 ms-swift、swift sft/train/infer/deploy/export/eval、本地大模型助手、LoRA/QLoRA 微调、模型本地部署、模型量化（AWQ/GPTQ/BNB/FP8）、vLLM/SGLang 推理加速、自定义数据集训练、显存不足 OOM、模型下载失败、Qwen/DeepSeek/GLM 等模型本地运行与微调时使用。适用于 Linux/Windows 单机场景，涵盖环境检查、安装、推理、微调、部署 API、量化导出、评测及常见故障排查。
---

# ms-swift 本地大模型部署与微调

## Overview

适用平台：DeepSeek Harness（DSH）原生技能（已在本地 DSH 环境验证，2026-12-15）；豆包（Doubao）、豆包工作（Doubao Work）的工作任务模式为结构适配，尚未在对应客户端实测；客户端导入入口与行为可能随版本变化。

本项目为第三方非官方扩展，与字节跳动、豆包或豆包工作不存在隶属、赞助、认证或背书关系；“豆包”“豆包工作” 及相关标识归各自权利人所有。本项目只提供本地技能文件夹，不修改客户端、不绕过权限、认证或审核。

ms-swift 是魔搭社区的大模型/多模态微调部署框架，支持 600+ 纯文本模型、400+ 多模态模型的训练（预训练、SFT、人类对齐）、推理、评测、量化与部署。本技能指导使用 `swift` CLI 在本地完成全流程操作，并解决实际落地问题（显存、下载、格式、Windows 兼容等）。

命令入口速览（ms-swift 4.x）：

| 任务 | 命令 |
|---|---|
| 环境检查 | `python scripts/check_env.py` |
| 推理 | `swift infer` |
| 训练 | `swift train`（`swift sft` 为 SFT 别名） |
| 部署 API | `swift deploy` |
| Web-UI | `swift app` |
| 导出/合并/量化 | `swift export` |
| 评测 | `swift eval` |

## 工作流决策树

接到用户请求后，先判断任务类型，再进入对应章节：

1. **环境问题/装不上/跑不起来** → [环境检查与安装](#环境检查与安装)，先用 `scripts/check_env.py` 拿到 python/torch/CUDA/ms-swift 版本与 GPU 信息，再对症处理。
2. **跑模型对话/批量推理/看图看视频** → [推理](#推理)。
3. **给模型提供 API 服务（OpenAI 兼容接口）** → [部署](#部署)。
4. **用自己的数据微调模型（指令跟随/自我认知/Agent/多模态）** → [训练](#训练)，数据格式见 `references/dataset-formats.md`，可用 `scripts/build_dataset.py` 生成数据集。
5. **训练完要合并权重、量化变小、推送模型** → [导出与量化](#导出与量化)。
6. **评估模型能力/跑分** → [评测](#评测)。
7. **报错、显存不足、下载失败等** → `references/troubleshooting.md` 按症状查找；先看错误原文再选对策。

> 任何操作前先确认用户硬件：`nvidia-smi` 看显存，CPU-only/Apple Silicon 走 `--infer_backend transformers` 且训练需小模型（≤3B）或量化。

## 环境检查与安装

### 1. 环境检查（先做）

```bash
python scripts/check_env.py
```

输出 python、torch、CUDA 可用性、GPU 型号/数量、ms-swift/transformers 版本、swift CLI 是否可用。若 ms-swift 未安装，继续安装；若 CUDA 不可用，按 [troubleshooting](#references) 处理。

### 2. 安装 ms-swift

```bash
# 全量能力（训练+推理+部署+量化+评测，推荐）
pip install 'ms-swift[all]' -U

# 仅 LLM 训练
pip install 'ms-swift[llm]' -U

# 加速引擎按需补充
pip install vllm   # 仅 Linux；推理加速
```

- 要求 Python ≥ 3.8（建议 3.10+），torch ≥ 2.0。建议先建独立 conda 环境：`conda create -n swift python=3.10 && conda activate swift`。
- 国内网络可先配置镜像源：`pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/`。
- 验证：`swift --version`。

### 3. 模型下载说明

- 默认从 **ModelScope（魔搭）** 下载模型和数据集，国内速度快。要改用 HuggingFace，命令加 `--use_hf true`。
- 可先用 `modelscope download --model <model_id>` 或 `huggingface-cli download <model_id>` 预下载到缓存，之后 `--model <model_id>` 直接命中缓存。
- 下载慢/失败的处理见 `references/troubleshooting.md`。

## 推理

### CLI 交互式推理

```bash
# 全参数模型（transformer 后端，CPU/GPU 通用）
swift infer --model Qwen/Qwen3-4B-Instruct-2507 --infer_backend transformers --stream true --max_new_tokens 2048

# LoRA 微调后模型（--adapters 自动读取 checkpoint 里的 args.json，可省略 --model）
swift infer --adapters output/xxx/checkpoint-1000 --stream true --temperature 0

# 用 vLLM 加速（仅 Linux；需先 pip install vllm）
swift infer --model Qwen/Qwen3-4B-Instruct-2507 --infer_backend vllm --merge_lora true --vllm_max_model_len 8192
```

- 推理特殊指令：`multi-line` 多行输入（`#` 结束）、`clear` 清历史、`exit` 退出。
- 多模态模型：推理时在 query 里写 `<image>`/`<video>`/`<audio>` 标签，按提示输入路径/URL。显存不足先设环境变量 `MAX_PIXELS`、`VIDEO_MAX_PIXELS`、`FPS_MAX_FRAMES`。
- batch 推理：`--max_batch_size N`（不可与 `--stream true` 同用）。
- 保存结果：`--result_path <path>`；输出 logprobs：`--logprobs true`。

### Web-UI 推理

```bash
swift app --model Qwen/Qwen3-4B-Instruct-2507
```

### Python 推理（脚本/批量场景）

```python
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '0'
from swift.infer_engine import TransformersEngine, RequestConfig, InferRequest
engine = TransformersEngine('Qwen/Qwen3-4B-Instruct-2507', max_batch_size=2)
reqs = [InferRequest(messages=[{'role': 'user', 'content': '介绍一下大连'}])]
resp = engine.infer(reqs, RequestConfig(max_tokens=512, temperature=0))
print(resp[0].choices[0].message.content)
```

## 部署

### 服务端

```bash
# transformers 后端（Windows/无 vLLM 环境也能起 OpenAI 兼容服务）
swift deploy --model Qwen/Qwen3-4B-Instruct-2507 --infer_backend transformers --served_model_name my-assistant

# vLLM 加速（Linux）
swift deploy --model Qwen/Qwen3-4B-Instruct-2507 --infer_backend vllm --served_model_name my-assistant
```

- 启动后监听 `http://localhost:8000/v1`，OpenAI 兼容接口（chat completions、embeddings 等）。
- LoRA 模型：`swift deploy --adapters output/xxx/checkpoint-1000 --served_model_name xxx`；多 LoRA 同时挂载见 ms-swift 官方文档。
- 多模态部署：设置 `MAX_PIXELS` 等环境变量，并可用 `--vllm_limit_mm_per_prompt '{"image": 5, "video": 2}'`。
- vLLM OOM：调小 `--vllm_max_model_len`、`--vllm_max_num_seqs`，调低 `--vllm_gpu_memory_utilization`，或 `--vllm_enforce_eager true`。

### 客户端调用

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "my-assistant", "messages": [{"role": "user", "content": "你好"}], "max_tokens": 256}'
```

```python
from openai import OpenAI
client = OpenAI(api_key='EMPTY', base_url='http://127.0.0.1:8000/v1')
resp = client.chat.completions.create(model='my-assistant',
                                      messages=[{'role': 'user', 'content': '你好'}])
print(resp.choices[0].message.content)
```

## 训练

### 最小 SFT 示例（LoRA，单卡）

```bash
swift train \
  --model Qwen/Qwen3-4B-Instruct-2507 \
  --train_type lora \
  --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#500' \
            'swift/self-cognition#500' \
  --torch_dtype bfloat16 \
  --num_train_epochs 1 \
  --per_device_train_batch_size 1 \
  --per_device_eval_batch_size 1 \
  --learning_rate 1e-4 \
  --lora_rank 8 --lora_alpha 32 \
  --target_modules all-linear \
  --gradient_accumulation_steps 16 \
  --eval_steps 50 --save_steps 50 --save_total_limit 2 \
  --logging_steps 5 --max_length 2048 \
  --output_dir output \
  --warmup_ratio 0.05 --dataloader_num_workers 4 \
  --model_author my-name --model_name my-assistant
```

要点：

- `--train_type`：`lora`（默认）/`full`/`qlora`（用 `--quant_bits 4` 触发 QLoRA）等。**QLoRA 训练后无法 merge LoRA，也无法用 vLLM 加速，非显存所迫建议用 LoRA 或全参。**
- `--dataset` 传本地路径或 ModelScope/HF 数据集 id，多个用空格分隔；`#N` 后缀表示只取前 N 条做快速验证。
- 自定义数据集：见 `references/dataset-formats.md`；可用 `scripts/build_dataset.py` 从自己的 CSV/JSON 生成。
- 7B 模型 LoRA 约需 13GB 显存；QLoRA 约 9GB。显存不够 → 减小 `max_length`、`per_device_train_batch_size`、`lora_rank`，加大 `gradient_accumulation_steps`；仍不够用 DeepSpeed：`--deepspeed zero2`（单机多卡）或 `--deepspeed zero3`（显存更省）。
- 模型默认从 ModelScope 下载；换 HF 加 `--use_hf true`。

### 其他训练任务

| 任务 | 命令/参数 |
|---|---|
| 预训练 | `swift train --train_type pt ...` |
| DPO 对齐 | `swift train --train_type dpo ...`（数据集含 chosen/rejected） |
| GRPO 强化学习 | `swift train --train_type grpo ...`（需 vLLM，仅 Linux） |
| 多模态 | 同 SFT 命令，数据集带 image/video/audio 字段即可 |

### 训练后推理/部署

```bash
swift infer --adapters output/xxx/checkpoint-1000 --stream true
swift deploy --adapters output/xxx/checkpoint-1000 --served_model_name my-assistant
```

`--adapters` 指向 last checkpoint 目录即可，swift 自动读取训练参数；若不希望自动读取用 `--load_args false`。

## 导出与量化

### 合并 LoRA 权重

```bash
swift export --adapters output/xxx/checkpoint-1000 --merge_lora
# 输出默认在 <checkpoint>-merged 目录，之后可直接用 --model <merged路径> 部署/推理
```

### 量化导出

```bash
# AWQ/GPTQ 需要校准数据集，效果好但慢；FP8/BNB 无需校准、速度快
swift export --model Qwen/Qwen3-4B-Instruct-2507 --quant_method awq --quant_bits 4
swift export --model Qwen/Qwen3-4B-Instruct-2507 --quant_method gptq --quant_bits 4
swift export --model Qwen/Qwen3-4B-Instruct-2507 --quant_method bnb --quant_bits 4
```

- 单卡放不下量化过程：加 `--device_map cpu`。
- 直接用已量化模型推理：`--model Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4`。
- 推送 ModelScope：`swift export --adapters <ckpt> --push_to_hub true --hub_model_id <id> --hub_token <token>`。

## 评测

```bash
swift eval --model Qwen/Qwen3-4B-Instruct-2507 --eval_dataset ceval
# LoRA 模型
swift eval --adapters output/xxx/checkpoint-1000 --eval_dataset ceval
```

- 评测后端为 EvalScope，支持 100+ 数据集（ceval、mmlu、gsm8k 等）。详见官方文档，常用即可，无需展开。

## 交付/完成标准

- 部署任务：服务能通过 curl/OpenAI SDK 成功返回（用真实请求验证，不只是"启动成功"）。
- 微调任务：训练无报错且 checkpoint 目录存在；用 `swift infer --adapters <ckpt>` 验证效果；数据格式错误会在 `dataset_info` 阶段报错，需先修数据。
- 环境任务：`scripts/check_env.py` 显示关键组件可用，给出用户下一步可执行命令。
- 遇到报错先读错误原文，按 `references/troubleshooting.md` 对号入座；不确定时保留完整报错再决策，不猜测。

## Resources

### scripts/

- `check_env.py`：环境检查（python/torch/CUDA/GPU/ms-swift/transformers/swift CLI），任务开始时优先运行。
- `build_dataset.py`：把用户的 CSV/JSON/JSONL（如 指令-回答）转成 ms-swift 标准 messages 格式 JSONL。

### references/

- `commands.md`：swift CLI 常用参数速查表（训练/推理/部署/导出）。
- `dataset-formats.md`：支持的数据集格式（messages/alpaca/多轮/多模态/对齐任务）与字段映射。
- `troubleshooting.md`：常见问题与解决方案（OOM、下载失败、Windows 兼容、量化报错、CUDA 等）。

官方文档：https://swift.readthedocs.io/zh-cn/latest/ ｜ 源码：https://github.com/modelscope/ms-swift
