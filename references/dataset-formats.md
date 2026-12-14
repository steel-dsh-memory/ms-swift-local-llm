# ms-swift 数据集格式

> 自定义数据集文档：
> https://swift.readthedocs.io/zh-cn/latest/Customization/Custom-dataset.html
> 支持文件类型：json、jsonl、csv、parquet、arrow。`--dataset <路径或数据集id>` 直接指定。

## 1. messages 格式（推荐，官方原生）

多轮对话/带 system 的最通用格式：

```jsonl
{"messages": [{"role": "system", "content": "你是严谨的数学老师。"},
              {"role": "user", "content": "1+1=?"},
              {"role": "assistant", "content": "2"}]}
{"messages": [{"role": "user", "content": "你好"},
              {"role": "assistant", "content": "你好，有什么可以帮你？"},
              {"role": "user", "content": "推荐大连景点"},
              {"role": "assistant", "content": "星海广场、老虎滩、金石滩……"}]}
```

- role 取值：`system` / `user` / `assistant` / `tool`（配合 tools 字段做 Agent）。
- 兼容字段名：`conversations`、`conversation` 也会被自动转换。

## 2. alpaca 格式（自动转换）

```json
{"system": "你是客服助手", "instruction": "如何退换货", "input": "我买的外套尺码不对", "output": "请在订单页申请退货……"}
```

- 字段别名（自动识别，无需统一命名）：
  - query 类：`query` / `prompt` / `input` / `instruction` / `question` / `problem`
  - response 类：`response` / `answer` / `output` / `targets` / `target` / `answer_key` / `answers` / `solution` / `text` / `completion` / `content`
  - system：`system` / `system_prompt`
- 多轮：加 `"history": [["问1","答1"],["问2","答2"]]`。

## 3. 训练任务专用字段

| 任务 | 字段 |
|---|---|
| DPO | `chosen`（含 messages 的完整优答对话）、`rejected`（劣答对话） |
| RM（奖励模型） | `messages` + `labels`（0/1 打分） |
| KTO | `messages` + `label`（true/false） |
| 预训练 | `text` 纯文本 |

## 4. 多模态

在 messages 的 user content 里用标签占位，并用同名字段提供媒体：

```jsonl
{"messages": [{"role": "user", "content": "<image>这张图里有什么？"},
              {"role": "assistant", "content": "一只猫。"}],
 "images": ["/path/to/cat.jpg"]}
{"messages": [{"role": "user", "content": "<video>描述这个视频"},
              {"role": "assistant", "content": "孩子在床上看书。"}],
 "videos": ["/path/to/baby.mp4"]}
```

标签：`<image>` / `<video>` / `<audio>`，多个媒体就写多个标签。

## 5. Agent / 工具调用

```jsonl
{"messages": [{"role": "system", "content": "你是助手，可以调用工具。"},
              {"role": "user", "content": "帮我在屏幕上点一下"},
              {"role": "assistant", "content": "好的", "tool_calls": [{"type": "function", "function": {"name": "click", "arguments": "{\"x\": 10, \"y\": 20}"}}]},
              {"role": "tool", "content": "{\"ok\": true}"},
              {"role": "assistant", "content": "已点击。"}],
 "tools": ["[{\"type\": \"function\", \"function\": {\"name\": \"click\", \"description\": \"点击屏幕\", \"parameters\": {\"type\": \"object\", \"properties\": {\"x\": {\"type\": \"integer\"}, \"y\": {\"type\": \"integer\"}}}}}]"]}
```

## 6. 实用技巧

- **快速验证**：`--dataset '你的数据.jsonl#200'` 只取前 200 条，先跑通再全量。
- **多个数据集**：`--dataset a.jsonl b.jsonl 'AI-ModelScope/xxx#500'` 空格分隔。
- **内置数据集**：训练时 `--dataset <id>` 直接用内置集，如 `swift/self-cognition`（自我认知，配合 `--model_author`/`--model_name` 生效）、`AI-ModelScope/alpaca-gpt4-data-zh`。
- **格式自查**：先 `swift infer --model <小模型> --val_dataset 你的数据.jsonl --max_new_tokens 8` 或用 `scripts/build_dataset.py` 生成标准格式；报错通常在 `dataset_info` 阶段出现，看日志中具体字段。
- 数据规模参考：指令微调通常数千条起步；LoRA 对小数据（几百条）也能学出风格与知识。
