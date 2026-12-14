# swift CLI 常用参数速查

> 基于 ms-swift 4.x。`🔥` 为核心参数。完整参数见官方文档
> https://swift.readthedocs.io/zh-cn/latest/Instruction/Command-line-parameters.html

## 通用参数（所有命令可用）

| 参数 | 说明 | 示例 |
|---|---|---|
| `--model` | 模型 id（ModelScope/HF）或本地路径 | `Qwen/Qwen3-4B-Instruct-2507` |
| `--adapters` | LoRA checkpoint 目录，可多个 | `output/xxx/checkpoint-1000` |
| `--use_hf` | 改用 HuggingFace 下载（默认 ModelScope） | `--use_hf true` |
| `--torch_dtype` | 加载/训练精度 | `bfloat16` / `float16` |
| `--device_map` | 设备映射（多卡/CPU 量化） | `auto` / `cpu` / `cuda:0` |
| `--max_length` | 最大序列长度（训练/推理上下文） | `2048` |
| `--seed` | 随机种子 | `42` |
| `--log_level` | 日志级别 | `info` |

## 训练（swift train / swift sft）

| 参数 | 说明 | 示例/默认 |
|---|---|---|
| `--train_type` | 训练类型 | `lora`(默认)/`full`/`longlora`/`adalora`/`llamapro`/`adapter`/`vera`/`boft`/`fourierft`/`reft` |
| `--tuner_backend` | 微调后端 | `peft`(默认)/`unsloth` |
| `--dataset` | 数据集（本地路径或 id，可多个，`#N` 取前 N 条） | `'AI-ModelScope/alpaca-gpt4-data-zh#500'` |
| `--val_dataset` | 验证集 | `AI-ModelScope/alpaca-gpt4-data-zh` |
| `--split_dataset_ratio` | 从训练集切验证集比例 | `0.01` |
| `--num_train_epochs` | 训练轮数 | `1` |
| `--per_device_train_batch_size` | 单卡 batch | `1` |
| `--per_device_eval_batch_size` | 验证 batch | `1` |
| `--gradient_accumulation_steps` | 梯度累积 | `16` |
| `--learning_rate` | 学习率 | `1e-4` |
| `--lora_rank` / `--lora_alpha` | LoRA 秩/alpha | `8` / `32` |
| `--target_modules` | LoRA 目标模块 | `all-linear` / `all` |
| `--quant_bits` | QLoRA 量化位数（触发 QLoRA） | `4` |
| `--deepspeed` | DeepSpeed 配置 | `zero2` / `zero3` / 配置文件路径 |
| `--fsdp` | FSDP2 配置 | `fsdp2` |
| `--output_dir` | 输出目录 | `output` |
| `--save_steps` / `--eval_steps` | 保存/验证步数 | `50` |
| `--save_total_limit` | 保留 checkpoint 数 | `2` |
| `--logging_steps` | 日志步数 | `5` |
| `--warmup_ratio` | 预热比例 | `0.05` |
| `--dataloader_num_workers` | 数据加载线程 | `4` |
| `--model_author` / `--model_name` | 自我认知数据生效的模型名 | `swift` / `swift-robot` |
| `--rlhf_type` / `--train_type dpo|rm|kto|orpo|simpo|cpo|gkd|grpo` | 对齐/RL 任务 | `--train_type dpo` |
| `--use_swift_dataloader` | 使用 swift 数据加载器（大并发数据） | `true` |

## 推理（swift infer）

| 参数 | 说明 | 示例/默认 |
|---|---|---|
| `--infer_backend` | 推理后端 | `transformers`(默认)/`vllm`/`sglang`/`lmdeploy` |
| `--stream` | 流式输出 | `true` |
| `--temperature` | 采样温度 | `0` |
| `--max_new_tokens` | 生成最大 token 数 | `2048` |
| `--top_p` / `--top_k` | 采样参数 | `0.9` |
| `--max_batch_size` | batch 推理（不可与 stream 同用） | `4` |
| `--result_path` | 推理结果保存路径 | `infer_result.jsonl` |
| `--logprobs` | 输出 logprobs | `true` |
| `--merge_lora` | 推理时先合并 LoRA | `true` |
| `--load_args` | 是否从 adapters 自动读训练参数 | 默认 `true` |
| `--val_dataset` | 数据集批量推理 | `AI-ModelScope/alpaca-gpt4-data-zh` |

## 部署（swift deploy）

| 参数 | 说明 | 示例/默认 |
|---|---|---|
| `--infer_backend` | 部署后端 | `transformers`/`vllm`/`sglang`/`lmdeploy` |
| `--served_model_name` | API 中暴露的模型名 | `my-assistant` |
| `--host` / `--port` | 监听地址/端口 | `0.0.0.0` / `8000` |
| `--vllm_max_model_len` | vLLM 最大上下文 | `8192` |
| `--vllm_gpu_memory_utilization` | vLLM 显存利用率 | `0.9` |
| `--vllm_max_num_seqs` | vLLM 并发序列数 | `256` |
| `--vllm_enforce_eager` | 关闭 CUDA graph（省显存） | `true` |
| `--vllm_tensor_parallel_size` | vLLM 张量并行 | `2` |
| `--vllm_limit_mm_per_prompt` | 多模态每请求媒体数上限 | `'{"image": 5, "video": 2}'` |
| `--max_new_tokens` | 服务端默认生成上限 | `2048` |

## 导出（swift export）

| 参数 | 说明 | 示例 |
|---|---|---|
| `--merge_lora` | 合并 LoRA 到基座 | `--merge_lora` |
| `--quant_method` | 量化方法 | `awq`/`gptq`/`bnb`/`fp8` |
| `--quant_bits` | 量化位数 | `4` |
| `--quant_n_samples` | AWQ/GPTQ 校准采样数 | `256` |
| `--quant_batch_size` | 量化 batch | `1` |
| `--group_size` | 量化 group 大小 | `128` |
| `--device_map cpu` | 单卡放不下时用 CPU 量化 | `--device_map cpu` |
| `--push_to_hub` | 推送到 ModelScope/HF | `true` |
| `--hub_model_id` / `--hub_token` | 推送目标 id / token | `<your-model-id>` |

## 环境变量

| 变量 | 说明 |
|---|---|
| `CUDA_VISIBLE_DEVICES` | 指定 GPU，如 `0`、`0,1` |
| `MAX_PIXELS` | 多模态图片最大像素（VL 模型 OOM 时调小） |
| `VIDEO_MAX_PIXELS` | 多模态视频最大像素 |
| `FPS_MAX_FRAMES` | 视频抽帧上限 |
| `HF_ENDPOINT` | HF 镜像，如 `https://hf-mirror.com` |
| `MODELSCOPE_CACHE` | ModelScope 缓存目录 |

## 常用组合速记

```bash
# 快速验证一个小模型能不能跑
swift infer --model Qwen/Qwen3-0.6B-Instruct --stream true

# 最小微调（显存最省）
swift train --model Qwen/Qwen3-4B-Instruct-2507 --dataset your_data.jsonl \
  --train_type lora --max_length 1024 --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 16 --num_train_epochs 1 --output_dir output

# 合并+部署一条龙
swift export --adapters output/xxx/checkpoint-1000 --merge_lora
swift deploy --model output/xxx/checkpoint-1000-merged --served_model_name app
```
