"""输入校验辅助函数."""


def validate_required(value: str, field_name: str) -> None:
    """校验必填字段非空."""
    if not value.strip():
        raise ValueError(f"{field_name} 不能为空")


def validate_max_length(value: str, max_len: int, field_name: str) -> None:
    """校验字段不超过最大长度."""
    if len(value) > max_len:
        raise ValueError(f"{field_name} 不能超过 {max_len} 个字符")


def validate_printable(value: str, field_name: str) -> None:
    """校验字符串只包含可打印字符."""
    if not value.isprintable() or "\t" in value or "\n" in value or "\r" in value:
        raise ValueError(f"{field_name} 包含非法字符")
