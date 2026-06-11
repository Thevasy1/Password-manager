"""Category 数据模型."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Category:
    """账号分类.

    Attributes:
        name: 分类名称（唯一）。
        is_system: 是否为系统预设分类，系统分类不可删除。
        sort_order: 排序权重。
    """

    name: str
    is_system: bool = False
    sort_order: int = 0
    id: int | None = None
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
