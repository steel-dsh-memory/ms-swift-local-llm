#!/usr/bin/env python3
"""ms-swift 本地环境检查脚本（跨平台：Windows / Linux / macOS）。

用法:
    python check_env.py

输出 python/torch/CUDA/GPU/ms-swift/transformers 版本与磁盘空间，
并给出环境是否可用的结论。所有检测失败均不中断，以 '未安装/未找到' 标注。
"""
import importlib.util
import platform
import shutil
import subprocess
import sys


def _fmt_ver(module_name: str) -> str:
    """尝试导入模块并返回版本号。"""
    try:
        mod = importlib.import_module(module_name)
        return str(getattr(mod, "__version__", "已安装(版本未知)"))
    except Exception as e:  # noqa: BLE001
        return f"未安装({e.__class__.__name__})"


def _cmd_first_line(cmd: str, *args: str) -> str:
    """执行外部命令并返回第一行输出（用于 nvidia-smi / swift --version）。"""
    exe = shutil.which(cmd)
    if not exe:
        return "未找到"
    try:
        r = subprocess.run(
            [cmd, *args], capture_output=True, text=True, timeout=10, errors="replace"
        )
        full = ((r.stdout or "") + (r.stderr or "")).strip()
        lines = full.splitlines()
        if r.returncode != 0 or "Traceback" in full:
            return f"命令存在但执行异常(exit={r.returncode})"
        return lines[0][:140] if lines else f"exit={r.returncode}(无输出)"
    except Exception as e:  # noqa: BLE001
        return f"执行失败({e.__class__.__name__}: {e})"


def _torch_gpu_info() -> list[str]:
    """使用 torch 获取 GPU 信息；无 torch 或 GPU 时返回空列表。"""
    if importlib.util.find_spec("torch") is None:
        return []
    import torch

    if not torch.cuda.is_available():
        return [f"CUDA 可用: False (torch={torch.__version__}, cuda={torch.version.cuda or 'N/A'})"]
    lines = [f"CUDA 可用: True (torch={torch.__version__}, cuda={torch.version.cuda})"]
    lines.append(f"GPU 数量: {torch.cuda.device_count()}")
    for i in range(torch.cuda.device_count()):
        try:
            name = torch.cuda.get_device_name(i)
            lines.append(f"  GPU[{i}]: {name}")
        except Exception as e:  # noqa: BLE001
            lines.append(f"  GPU[{i}]: 读取失败({e.__class__.__name__})")
    return lines


def _nvidia_smi_info() -> str:
    """尽力读取 nvidia-smi 的显存信息（跨平台）。"""
    if shutil.which("nvidia-smi") is None:
        return "未找到 nvidia-smi"
    try:
        r = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=index,name,memory.total,memory.used,memory.free",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=30,
            errors="replace",
        )
        return (r.stdout or r.stderr).strip().splitlines()[0][:140] if (r.stdout or r.stderr) else "exit={} (无输出)".format(r.returncode)
    except Exception as e:  # noqa: BLE001
        return f"执行失败({e.__class__.__name__})"


def main() -> int:
    print("=" * 64)
    print("ms-swift 本地环境检查")
    print("=" * 64)

    print(f"\n[系统]")
    print(f"  平台: {platform.platform()}")
    print(f"  Python: {sys.version.split()[0]} ({sys.executable})")

    print(f"\n[关键依赖]")
    swift_mod = _fmt_ver("swift")
    print(f"  ms-swift:   {swift_mod}")
    print(f"  torch:      {_fmt_ver('torch')}")
    print(f"  transformers: {_fmt_ver('transformers')}")
    print(f"  peft:       {_fmt_ver('peft')}")
    print(f"  modelscope: {_fmt_ver('modelscope')}")

    print(f"\n[CLI]")
    # 模块未装时跳过 CLI 探测: 系统里可能有无关的 swift 命令(如 Swift 编译器), 探测会误导或挂起
    if swift_mod.startswith("未安装"):
        print(f"  swift: ms-swift 未安装, 跳过 CLI 探测(安装后执行 swift --version 验证)")
    else:
        print(f"  swift: {_cmd_first_line('swift', '--version')}")
    print(f"  nvidia-smi: {_nvidia_smi_info()}")

    print(f"\n[GPU (torch 视角)]")
    gpu_lines = _torch_gpu_info()
    if gpu_lines:
        for line in gpu_lines:
            print(f"  {line}")
    else:
        print("  torch 未安装或无法读取 GPU 信息")

    print(f"\n[磁盘 (当前目录)]")
    try:
        import os

        usage = shutil.disk_usage(os.getcwd())
        gb = 1024**3
        print(f"  总量: {usage.total / gb:.0f} GB, 可用: {usage.free / gb:.0f} GB")
    except Exception as e:  # noqa: BLE001
        print(f"  读取失败({e.__class__.__name__})")

    print("\n[结论]")
    swift_ok = not _fmt_ver("swift").startswith("未安装")
    cuda_lines = _torch_gpu_info()
    has_cuda = any("CUDA 可用: True" in line for line in cuda_lines)
    has_gpu = any(line.startswith("  GPU[") for line in cuda_lines)

    if not swift_ok:
        print("  ms-swift 未安装 → 先执行: pip install 'ms-swift[all]' -U")
    elif has_cuda:
        print("  ms-swift 已安装, CUDA 可用 → 可进行训练/推理/部署")
    elif has_gpu and not has_cuda:
        print("  ms-swift 已安装, 但 CUDA 不可用(torch 版本问题) → 按 troubleshooting.md 第 4 节处理")
    else:
        print("  ms-swift 已安装, 无 GPU → 只能 CPU 推理/小模型微调, vLLM 不可用")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows 控制台 UTF-8
    except Exception:  # noqa: BLE001
        pass
    sys.exit(main())
