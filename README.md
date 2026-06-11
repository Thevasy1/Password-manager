---
aliases: [密码管理器, Local Password Manager, PM]
tags: [项目/练手, 技术栈/PySide6, 技术栈/SQLite, 技术栈/加密]
created: 2026-06-11
---

# 本地离线密码管理器 🔐

> 一个纯离线、AES-256-GCM 加密、可打包 EXE 的桌面密码管理工具。
> 基于 **PySide6 + SQLite + cryptography**，遵循软件工程分层架构。

## 核心功能 ✨

- [x] 账号密码 [[CRUD]]（新增、查询、修改、删除）
- [x] [[AES-256-GCM]] 对称加密存储，磁盘始终密文
- [x] [[Argon2id]] 密钥派生，防暴力破解
- [x] 一键复制账号 / 密码（调用系统剪贴板，15s 自动清空）
- [x] 随机密码生成器（可配置长度与字符集，含 [[密码强度检测]]）
- [x] 全局模糊搜索（名称、账号、备注）
- [x] 分类管理（网站 / 软件 / 校园 + 自定义）
- [x] 数据加密备份 & 恢复（`.pmbak` 加密备份文件）
- [x] 空闲自动锁定
- [x] 桌面 GUI（[[Obsidian 设计风格]] 深色 / 浅色主题）

## 项目亮点 🌟

- **隐私安全** — 纯离线，零网络请求，[[AES加密]] 杜绝明文泄漏
- **工程规范** — 四层分层架构：`ui/` → `services/` → `persistence/` → `models/`
- **可落地部署** — [[PyInstaller]] 打包为单文件 EXE，开箱即用
- **代码质量** — ruff 零警告 + mypy strict 模式 + 41 个单元测试

## 技术栈 🧰

| 层级 | 技术选型 |
|------|----------|
| 界面层 | [[PySide6]] (Qt 6) + QSS 主题引擎 |
| 业务逻辑层 | Python 服务层，加解密编排 + 输入校验 |
| 数据持久层 | [[SQLite]] (WAL 模式) + sqlite3 |
| 加密层 | `cryptography.hazmat` (AES-256-GCM) + `argon2-cffi` (Argon2id) |
| 打包部署 | [[PyInstaller]] (--onefile --noconsole) |
| 工具链 | uv + ruff + mypy + pytest |

## 快速开始 🚀

### 环境要求

- Python ≥ 3.10
- [uv](https://docs.astral.sh/uv/) 包管理器

### 安装与运行

```bash
git clone <repo-url>
cd password-manager

# 安装依赖
uv sync

# 启动应用
uv run password-manager
```

### 开发工具

```bash
uv sync --group dev       # 安装开发依赖
uv run pytest -v          # 运行 41 个测试用例
uv run ruff check src/    # 代码风格检查
uv run mypy src/          # 类型检查
```

### 打包为 EXE

```bash
# Windows
scripts\build_exe.bat

# macOS / Linux
bash scripts/build_exe.sh
```

> [!tip] 打包产物
> `dist/PasswordManager.exe` 为单文件可执行程序，无需安装 Python 环境。

## 安全设计 🔒

### 主密码流程

```mermaid
graph LR
    A[主密码] --> B[Argon2id + Salt]
    B --> C[派生密钥 32B]
    C --> D{首次设置?}
    D -->|是| E[加密验证 BLOB + 存 Salt]
    D -->|否| F[解密验证 BLOB]
    F -->|成功| G[密钥驻留内存]
    F -->|失败| H[拒绝解锁]
```

### 密码存储

- 每个密码字段独立加密：`nonce (12B) + AES-256-GCM 密文`
- 密钥仅驻留内存，不写入磁盘
- 数据库文件即使被复制，无主密码无法解密

### 备份安全

- 备份文件格式：`[魔数 PMBK (4B)][版本 (2B)][AES-GCM 加密 JSON]`
- 恢复时需正确主密码 → 解密 → JSON 反序列化 → 去重导入

> [!warning] 重要
> 请妥善保管主密码。主密码丢失后，所有加密数据将**无法恢复**。

## 备份与恢复流程

1. 点击「💾 备份」→ 选择保存路径 → 导出 `.pmbak` 加密文件
2. 点击「📥 恢复」→ 选择备份文件 → 输入主密码 → 数据去重导入

> [!tip] 提示
> 备份文件自带 **AES-GCM 认证标签**，任何篡改都会被检测并拒绝。

## 项目结构 🌲

```
password-manager/
├── src/password_manager/
│   ├── main.py                 # 应用入口 + 主题加载
│   ├── ui/                     # GUI 层（10 个组件 + 主题引擎）
│   │   ├── theme.py            # Obsidian 风格 QSS 主题
│   │   ├── main_window.py      # 主窗口
│   │   ├── lock_screen.py      # 锁定界面
│   │   ├── account_list.py     # 账号列表 + 搜索
│   │   ├── account_form.py     # 账号编辑弹窗
│   │   ├── password_gen.py     # 随机密码生成器
│   │   ├── category_mgr.py     # 分类管理
│   │   ├── backup_dialog.py    # 备份恢复
│   │   └── settings_dialog.py  # 设置（含主题切换）
│   ├── services/               # 业务逻辑层（6 个服务）
│   ├── persistence/            # 数据持久层（4 个仓库）
│   ├── models/                 # 数据模型（3 个 dataclass）
│   └── utils/                  # 工具函数
├── tests/                      # 测试（41 个用例）
├── scripts/                    # 打包脚本
└── pyproject.toml              # 项目配置
```

## 相关文档

- [[设计文档#数据库ER图]]
- [[设计文档#加密流程图]]
- [[开发日志]]
- [[已知问题]]

## 后续迭代计划

- [ ] 支持 [[TOTP]] 动态验证码
- [ ] 自定义字段扩展
- [ ] 密码强度检测 & 弱密码提醒
- [x] ~~浅色 / 深色主题切换~~ ✅ 已完成
- [ ] 系统托盘最小化运行
- [ ] 备份文件自动定时导出

---

*Made with ❤️ using PySide6 + Python*
