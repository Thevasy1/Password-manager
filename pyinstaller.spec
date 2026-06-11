# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置 — 单文件 Windows EXE."""

from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

# 收集 argon2 和 cryptography 的隐藏模块
hiddenimports = []
hiddenimports += collect_submodules("argon2")
hiddenimports += collect_submodules("cryptography")
hiddenimports += collect_submodules("cryptography.hazmat")
hiddenimports += [
    "argon2._ffi",
    "argon2._legacy",
    "cryptography.hazmat.primitives.ciphers.aead",
]

a = Analysis(
    ["src/password_manager/main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, optimize=0)

# 单文件 EXE
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="PasswordManager",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 如有 .ico 文件可填入路径
)
