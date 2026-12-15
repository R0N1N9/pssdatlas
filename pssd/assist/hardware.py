"""Detect what this computer can run: OS, CPU, RAM, GPU and its memory.

Standard library only. Every probe is best-effort: a missing tool or an odd
output gives "unknown" rather than an error, so the helper always gets a
usable answer on Windows, macOS and Linux.
"""

from __future__ import annotations

import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass, field

GB = 1024 ** 3


@dataclass
class GPU:
    name: str
    vram_gb: float          # dedicated memory; for Apple Silicon, the unified memory
    vendor: str             # nvidia | amd | apple | intel | other
    unified: bool = False   # shares system RAM (Apple Silicon)


@dataclass
class Hardware:
    os: str
    os_version: str
    arch: str
    cpu: str
    cores: int
    ram_gb: float
    gpus: list[GPU] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def best_gpu(self) -> GPU | None:
        return max(self.gpus, key=lambda g: g.vram_gb, default=None)

    def as_dict(self) -> dict:
        return asdict(self)

    def summary(self) -> str:
        lines = [f"System: {self.os} {self.os_version} ({self.arch})",
                 f"CPU:    {self.cpu} ({self.cores} threads)",
                 f"RAM:    {self.ram_gb:.1f} GB"]
        if self.gpus:
            for g in self.gpus:
                kind = "unified memory" if g.unified else "VRAM"
                lines.append(f"GPU:    {g.name} ({g.vram_gb:.1f} GB {kind})")
        else:
            lines.append("GPU:    none found that local AI apps can use (models will run on the CPU)")
        lines += [f"Note:   {n}" for n in self.notes]
        return "\n".join(lines)


def _run(cmd: list[str], timeout: float = 8) -> str:
    if not shutil.which(cmd[0]):
        return ""
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


# ---- RAM -----------------------------------------------------------------------------------------

def _ram_bytes() -> int:
    system = platform.system()
    if system == "Linux":
        try:
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        return int(line.split()[1]) * 1024
        except OSError:
            pass
    if system == "Darwin":
        out = _run(["sysctl", "-n", "hw.memsize"])
        if out.strip().isdigit():
            return int(out.strip())
    if system == "Windows":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
        try:
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))  # type: ignore[attr-defined]
            return int(stat.ullTotalPhys)
        except Exception:
            pass
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (ValueError, OSError, AttributeError):
        return 0


def _cpu_name() -> str:
    system = platform.system()
    if system == "Darwin":
        out = _run(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
        if out:
            return out
    if system == "Linux":
        try:
            with open("/proc/cpuinfo") as f:
                for line in f:
                    if line.lower().startswith(("model name", "hardware")):
                        return line.split(":", 1)[1].strip()
        except OSError:
            pass
    return platform.processor() or platform.machine() or "unknown"


# ---- GPUs ----------------------------------------------------------------------------------------

def parse_nvidia_smi(out: str) -> list[GPU]:
    gpus = []
    for line in out.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2 and re.fullmatch(r"\d+(\.\d+)?", parts[-1]):
            gpus.append(GPU(name=",".join(parts[:-1]), vram_gb=float(parts[-1]) / 1024, vendor="nvidia"))
    return gpus


def parse_rocm_smi(out: str) -> list[GPU]:
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return []
    gpus = []
    for card, info in data.items():
        if not isinstance(info, dict):
            continue
        total = next((v for k, v in info.items() if "total" in k.lower() and "vram" in k.lower()), None)
        if total and str(total).isdigit():
            gpus.append(GPU(name=info.get("Card series") or info.get("Card SKU") or f"AMD {card}",
                            vram_gb=int(total) / GB, vendor="amd"))
    return gpus


def parse_windows_video(out: str) -> list[GPU]:
    """Output of the PowerShell query below: JSON list (or one object) of controllers."""
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        data = [data]
    gpus = []
    for d in data:
        name = (d.get("Name") or "").strip()
        if not name or "basic display" in name.lower() or "remote" in name.lower():
            continue
        vram = d.get("Mem") or d.get("AdapterRAM") or 0
        low = name.lower()
        vendor = ("nvidia" if "nvidia" in low else "amd" if ("amd" in low or "radeon" in low)
                  else "intel" if "intel" in low else "other")
        gpus.append(GPU(name=name, vram_gb=float(vram) / GB, vendor=vendor))
    return gpus


_WIN_GPU_PS = (
    "$r=@(); foreach($c in Get-CimInstance Win32_VideoController){"
    "$m=$c.AdapterRAM; $k=Get-ItemProperty -ErrorAction SilentlyContinue "
    "'HKLM:\\SYSTEM\\ControlSet001\\Control\\Class\\{4d36e968-e325-11ce-bfc1-08002be10318}\\0*' | "
    "Where-Object { $_.DriverDesc -eq $c.Name } | Select-Object -First 1; "
    "if($k -and $k.'HardwareInformation.qwMemorySize'){$m=$k.'HardwareInformation.qwMemorySize'}; "
    "$r+=[pscustomobject]@{Name=$c.Name;Mem=[double]$m}}; $r | ConvertTo-Json -Compress"
)


def _gpus(system: str, arch: str, ram_gb: float, cpu: str) -> list[GPU]:
    gpus = parse_nvidia_smi(_run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"]))
    if not gpus:
        gpus = parse_rocm_smi(_run(["rocm-smi", "--showproductname", "--showmeminfo", "vram", "--json"]))
    if system == "Darwin" and arch in ("arm64", "aarch64"):
        gpus.append(GPU(name=f"{cpu} GPU", vram_gb=ram_gb, vendor="apple", unified=True))
    if system == "Windows" and not gpus:
        gpus = parse_windows_video(_run(["powershell", "-NoProfile", "-Command", _WIN_GPU_PS], timeout=20))
    # Integrated Intel/other graphics share RAM and rarely help much; keep them for display only.
    return gpus


def detect() -> Hardware:
    system = platform.system() or "unknown"
    arch = platform.machine().lower()
    ram_gb = _ram_bytes() / GB
    cpu = _cpu_name()
    os_version = platform.mac_ver()[0] if system == "Darwin" else platform.release()
    hw = Hardware(os={"Darwin": "macOS"}.get(system, system), os_version=os_version, arch=arch, cpu=cpu,
                  cores=os.cpu_count() or 1, ram_gb=ram_gb)
    hw.gpus = _gpus(system, arch, ram_gb, cpu)
    if system == "Darwin" and arch == "x86_64":
        hw.notes.append("Intel Mac: models run on the CPU, so stick to small ones.")
    if any(g.vendor in ("intel", "other") for g in hw.gpus) and not any(g.vendor in ("nvidia", "amd", "apple")
                                                                       for g in hw.gpus):
        hw.notes.append("Only integrated graphics found; the CPU budget is used.")
    return hw
