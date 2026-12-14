# 常见问题排查

> 处理原则：先读完整报错原文，再按症状对号入座；不猜测、不盲目重装。
> 官方 FAQ：https://swift.readthedocs.io/zh-cn/latest/Instruction/Frequently-asked-questions.html

## 1. 显存不足（CUDA out of memory）

**训练 OOM：** 按以下顺序逐级降显存

1. 减小 `--max_length`（2048 → 1024/512）
2. 减小 `--per_device_train_batch_size` 到 1，加大 `--gradient_accumulation_steps` 保持等效 batch
3. 减小 `--lora_rank`（8 → 4）
4. 换小模型（7B → 4B → 0.6B）或换量化：`--quant_bits 4`（QLoRA）
5. 多卡：`CUDA_VISIBLE_DEVICES=0,1 swift train ... --deepspeed zero2`；单卡显存极限用 `--deepspeed zero3`
6. 长文本训练可用 `--train_type longlora` 或 FlashAttention 相关优化

参考显存：7B LoRA ≈ 13GB，7B QLoRA ≈ 9GB，4B LoRA ≈ 8-10GB，0.6B 任意卡都能跑。

**推理/部署 OOM：**

- transformers 后端：换小模型或量化模型；多模态设 `MAX_PIXELS`/`VIDEO_MAX_PIXELS`/`FPS_MAX_FRAMES` 调小
- vLLM 后端：调小 `--vllm_max_model_len`、`--vllm_max_num_seqs`；调低 `--vllm_gpu_memory_utilization`（0.9 → 0.7）；加 `--vllm_enforce_eager true`；多卡加 `--vllm_tensor_parallel_size`

## 2. 模型/数据集下载失败、下载慢

- 默认从 ModelScope 下载，国内一般较快；偶发失败重试一次即可
- 换 HF：命令加 `--use_hf true`；HF 慢可用镜像：`$env:HF_ENDPOINT="https://hf-mirror.com"`（Windows）或 `export HF_ENDPOINT=https://hf-mirror.com`
- 预下载到缓存：`modelscope download --model <id>` 或 `huggingface-cli download <id>`，之后 `--model <id>` 直接命中
- 断点续传：ModelScope/HF 下载器本身支持断点，重跑同一条命令即可
- 代理/证书问题：检查系统代理与 `SSL: CERTIFICATE_VERIFY_FAILED`，必要时临时关闭代理

## 3. Windows 环境限制（重要）

| 能力 | Windows 状态 | 处理 |
|---|---|---|
| vLLM 推理加速 | ❌ 不支持 | 用 `--infer_backend transformers`（`swift deploy` 同样可用，功能完整只是慢） |
| SGLang / LMDeploy | ❌ 多数不支持 | 同上 |
| DeepSpeed | ⚠️ 支持受限 | 优先单卡 LoRA；确需多卡建议换 WSL2/Linux |
| flash-attn | ⚠️ 需编译，常失败 | 用预编译 wheel；失败则跳过（swift 会回退到普通 attention），性能略降但可跑 |
| GRPO 等 RL | ❌ 依赖 vLLM | 建议在 Linux/WSL 环境 |

- Windows 建议 conda 环境：`conda create -n swift python=3.10`。
- 安装报 `Microsoft Visual C++ 14.0 required`：装 VS Build Tools（含 C++ 工作负载），或先避开需要编译的包。

## 4. CUDA / torch 版本不匹配

- `torch.cuda.is_available()` 为 False 而 `nvidia-smi` 正常：torch 是 CPU 版或 CUDA 版本不匹配
- 处理：按驱动支持的 CUDA 重装 torch，例如 `pip install torch --index-url https://download.pytorch.org/whl/cu124`（先 `nvidia-smi` 看驱动 CUDA 版本）
- `swift` 命令报 `CUDA error: no kernel image is available`：torch 与显卡算力不匹配，重装匹配的 torch

## 5. 数据集报错

- `dataset_info` 阶段报字段错误：数据不符合 [dataset-formats.md](dataset-formats.md)，用 messages/alpaca 标准字段；用 `scripts/build_dataset.py` 重新生成
- 报 `[Errno ...]` 找不到文件：路径含中文/空格要加引号；JSONL 每行一个 JSON 对象，不能用 JSON 数组
- 样本过多内存爆掉：`#N` 截取或 `--use_swift_dataloader true`

## 6. 微调后的问题

- **QLoRA 训练完不能 merge、不能用 vLLM**：QLoRA 的量化基座不支持合并；需部署加速请改用 LoRA/全参重新训练
- `--adapters` 没生效：确认路径是 checkpoint 目录（含 `args.json`），如 `output/xxx/checkpoint-500`
- 效果没变化/胡说八道：数据量太少、学习率过高（LoRA 建议 1e-4 左右）、轮数不够；先看训练 loss 是否下降
- 中文乱码/回复英文：数据里补中文示例，或检查数据 encoding（UTF-8）

## 7. 部署/API 问题

- 端口占用：`swift deploy` 默认 8000，占用则 `--port <其他>`
- 客户端 404：`model` 参数必须与 `--served_model_name` 一致；不带该参数时默认与模型 id 相同
- 只监听本机：默认 `0.0.0.0`，局域网访问要确认防火墙放行
- 服务起来了但响应很慢：Windows/transformers 后端正常现象，换小模型或量化模型；Linux 装 vLLM

## 8. 量化报错

- `AutoAWQ` 相关错误且没在量化：卸载 AutoAWQ 再推理（`pip uninstall autoawq`）；模型不支持 AWQ 时改用 GPTQ
- 量化时单卡放不下：`swift export ... --device_map cpu`
- GPTQ 校准集指定：`--quant_n_samples 256` 等，默认即可；量化完务必用 `swift infer --model <量化模型>` 实测

## 9. 其他高频问题

- `swift` 不是内部或外部命令：确认 `pip install 'ms-swift[all]'` 成功且当前环境正确（conda activate）
- 显存充足但训练很慢：`--dataloader_num_workers 4`；数据预处理慢可 `--use_swift_dataloader true`
- 多卡训练梯度不同步：加 `--deepspeed zero2`，不要手动设 `device_map`
- 推理卡住无输出：去掉 `--stream true` 重试；或 `--max_new_tokens` 设小先验证
- 国产卡（Ascend NPU）：参考官方 NPU 支持文档，需装适配版 torch
