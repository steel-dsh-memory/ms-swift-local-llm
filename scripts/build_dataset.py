#!/usr/bin/env python3
"""把用户的 CSV / JSON / JSONL 数据转成 ms-swift 标准 messages 格式 JSONL。

支持常见字段名自动识别（无需统一命名）：
  query 类:   query / prompt / input / instruction / question / problem
  response 类: response / answer / output / targets / target / answer_key
               / answers / solution / text / completion / content
  system 类:  system / system_prompt
  history 类: history (JSON 数组, 每项为 [问题, 回答] 或 {"q":..,"a":..})

用法:
    python build_dataset.py --input 你的数据.csv --output train.jsonl [--system "你是助手"] [--max-samples 1000]
    python build_dataset.py --input data.json --output train.jsonl
    python build_dataset.py --input data.jsonl --output train.jsonl

- 已是 messages 格式的记录会原样保留（仅校验）。
- 输出每行一个 JSON 对象（JSONL），可直接传给 swift 的 --dataset。
"""
import argparse
import csv
import json
import sys

QUERY_KEYS = ("query", "prompt", "input", "instruction", "question", "problem")
RESPONSE_KEYS = (
    "response", "answer", "output", "targets", "target",
    "answer_key", "answers", "solution", "text", "completion", "content",
)
SYSTEM_KEYS = ("system", "system_prompt")


def _find(record: dict, keys: tuple) -> str | None:
    """按别名顺序取第一个非空字段值。"""
    for k in keys:
        v = record.get(k)
        if v is not None and str(v).strip():
            return str(v)
    return None


def _parse_history(raw) -> list:
    """解析 history 字段为 [(user, assistant), ...] 列表。"""
    if not raw:
        return []
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            return []
    pairs = []
    for item in raw:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            pairs.append((str(item[0]), str(item[1])))
        elif isinstance(item, dict) and ("q" in item or "query" in item) and "a" in item:
            pairs.append((str(item.get("q") or item.get("query") or ""), str(item.get("a") or "")))
    return pairs


def _to_messages(record: dict, default_system: str | None) -> dict | None:
    """单条记录 → messages 格式 dict；无法解析返回 None。"""
    if "messages" in record and isinstance(record["messages"], list):
        msgs = record["messages"]
        if msgs and all(isinstance(m, dict) and m.get("role") for m in msgs):
            return {"messages": msgs}  # 已是标准格式, 原样保留
        return None

    query = _find(record, QUERY_KEYS)
    response = _find(record, RESPONSE_KEYS)
    if not query or not response:
        return None

    system = _find(record, SYSTEM_KEYS) or default_system
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    for user_turn, assistant_turn in _parse_history(record.get("history")):
        messages.append({"role": "user", "content": user_turn})
        messages.append({"role": "assistant", "content": assistant_turn})
    messages.append({"role": "user", "content": query})
    messages.append({"role": "assistant", "content": response})

    out = {"messages": messages}
    for key in ("images", "videos", "audios", "tools"):
        if key in record:
            out[key] = record[key]
    return out


def _iter_records(path: str):
    """按扩展名读取记录；csv/json/jsonl 均支持。"""
    if path.endswith(".csv"):
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if row:
                    yield row
        return
    if path.endswith(".json"):
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = data.get("data") or data.get("instances") or []
        if isinstance(data, list):
            for item in data:
                yield item
        return
    # 默认按 JSONL
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def main() -> int:
    ap = argparse.ArgumentParser(description="构建 ms-swift 标准 messages 格式数据集")
    ap.add_argument("--input", required=True, help="输入文件(csv/json/jsonl)")
    ap.add_argument("--output", default="train.jsonl", help="输出 JSONL 路径")
    ap.add_argument("--system", default=None, help="默认 system prompt(记录本身没有 system 字段时使用)")
    ap.add_argument("--max-samples", type=int, default=0, help="最多处理条数(0=全部)")
    args = ap.parse_args()

    converted, skipped, kept = 0, 0, 0
    with open(args.output, "w", encoding="utf-8", newline="") as out:
        for i, record in enumerate(_iter_records(args.input)):
            if args.max_samples and converted + kept >= args.max_samples:
                break
            if not isinstance(record, dict):
                skipped += 1
                continue
            msg = _to_messages(record, args.system)
            if msg is None:
                skipped += 1
                continue
            if "messages" in msg and record.get("messages") is not None:
                kept += 1  # 原样保留
            else:
                converted += 1
            out.write(json.dumps(msg, ensure_ascii=False) + "\n")

    print(f"完成: 输出 {args.output}")
    print(f"  新转换: {converted} 条, 原样保留: {kept} 条, 跳过: {skipped} 条")
    if converted + kept == 0:
        print("  警告: 没有可用记录! 请检查字段名(支持 instruction/output、question/answer、query/response 等)")
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    sys.exit(main())
