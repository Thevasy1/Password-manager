@echo off
REM ============================================
REM Password Manager - Windows EXE 构建脚本
REM ============================================
echo [1/2] Cleaning previous builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

echo [2/2] Building single-file EXE with PyInstaller...
uv run pyinstaller pyinstaller.spec --clean --noconfirm

echo.
echo ============================================
echo Build complete! EXE located at:
echo   dist\PasswordManager.exe
echo ============================================
pause
