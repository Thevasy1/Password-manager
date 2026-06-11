#!/bin/bash
# ============================================
# Password Manager - Unix EXE 构建脚本
# ============================================
set -euo pipefail

echo "[1/2] Cleaning previous builds..."
rm -rf dist build

echo "[2/2] Building single-file EXE with PyInstaller..."
uv run pyinstaller pyinstaller.spec --clean --noconfirm

echo ""
echo "============================================"
echo "Build complete! EXE located at:"
echo "  dist/PasswordManager"
echo "============================================"
