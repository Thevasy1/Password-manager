"""Account 数据模型."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Account:
    """一条账号密码记录.

    Attributes:
        name: 网站/应用名（明文存储，用于搜索）。
        account: 用户名/邮箱（明文存储，用于搜索）。
        password: 密码明文 — 仅在内存中短暂存在，存储时加密为 BLOB。
        notes: 备注（明文存储）。
        category_id: 所属分类 ID。
        created_at: 创建时间。
        updated_at: 最后修改时间。
    """

    name: str
    account: str = ""
    password: str | bytes = ""  # 明文 str 或加密后 bytes
    notes: str = ""
    category_id: int = 1
    id: int | None = None
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    updated_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
