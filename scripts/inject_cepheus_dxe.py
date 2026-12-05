#!/usr/bin/env python3
"""Add the UniXNU / DarwinBoot / ShengBootMemoryDxe components to the
xiaomi-cepheus device DXE/FDF includes.

The vendored aloha-cepheus.patch carries its four INF additions only for the
oneplus-guacamole device directory (a leftover from the raphael origin), but
the cepheus firmware build includes Device/$(TARGET_DEVICE)/DXE.* with
TARGET_DEVICE=xiaomi-cepheus. Without this step the firmware volume contains
no UniXNU driver, no UniXNU application, no DarwinBoot and no payload volume,
so BDS has nothing to boot and falls back to its front page.

Idempotent: existing entries are left alone.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "uefi")
dev = root / "Platforms/SurfaceDuo1Pkg/Device/xiaomi-cepheus"

DSC_ENTRIES = [
    "AndromedaPkg/Driver/ShengBootMemoryDxe/ShengBootMemoryDxe.inf",
    "UniXNUPkg/Application/UniXNU/UniXNU.inf",
    "UniXNUPkg/Driver/UniXNUDxe/UniXNUDxe.inf",
    "DarwinBootPkg/Driver/DarwinBoot.inf",
]
FDF_ENTRIES = [
    "INF UniXNUPkg/Application/UniXNU/UniXNU.inf",
    "INF UniXNUPkg/Driver/UniXNUDxe/UniXNUDxe.inf",
    "INF DarwinBootPkg/Driver/DarwinBoot.inf",
    "INF AndromedaPkg/Driver/ShengBootMemoryDxe/ShengBootMemoryDxe.inf",
]


def ensure(path: Path, entries, comment: str):
    if not path.is_file():
        sys.exit(f"FATAL: {path} missing")
    text = path.read_text(encoding="utf-8")
    missing = [entry for entry in entries if entry not in text]
    if not missing:
        print(f"  ok       {path.name}")
        return
    if not text.endswith("\n"):
        text += "\n"
    text += f"\n# {comment}\n"
    text += "\n".join(missing) + "\n"
    path.write_text(text, encoding="utf-8")
    print(f"  patched  {path.name} (+{len(missing)} entries)")


ensure(dev / "DXE.dsc.inc", DSC_ENTRIES,
       "UniXNU components (injected by scripts/inject_cepheus_dxe.py)")
ensure(dev / "DXE.inc", FDF_ENTRIES,
       "UniXNU components (injected by scripts/inject_cepheus_dxe.py)")
print("cepheus DXE includes: UniXNU components present")
