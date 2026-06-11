"""PasswordPolicy 数据模型 — 随机密码生成策略."""

from dataclasses import dataclass


@dataclass
class PasswordPolicy:
    """密码生成策略配置.

    Attributes:
        length: 密码长度。
        use_upper: 包含大写字母。
        use_lower: 包含小写字母。
        use_digits: 包含数字。
        use_symbols: 包含特殊符号。
    """

    length: int = 16
    use_upper: bool = True
    use_lower: bool = True
    use_digits: bool = True
    use_symbols: bool = True

    def validate(self) -> None:
        """校验策略有效性，至少选中一种字符集."""
        if self.length < 4:
            raise ValueError("密码长度至少为 4")
        if not any([self.use_upper, self.use_lower, self.use_digits, self.use_symbols]):
            raise ValueError("至少需要选择一种字符集")
