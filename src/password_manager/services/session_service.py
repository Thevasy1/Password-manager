"""会话管理 — 密钥驻留内存、空闲超时自动锁定."""

import time

from password_manager.utils.constants import DEFAULT_AUTO_LOCK_MINUTES


class SessionService:
    """管理应用解锁状态与会话密钥.

    派生密钥仅在内存中保存，不写入磁盘。
    支持空闲超时自动锁定。
    """

    def __init__(self) -> None:
        self._derived_key: bytes | None = None
        self._unlock_time: float = 0.0
        self._last_activity: float = 0.0
        self._auto_lock_minutes: int = DEFAULT_AUTO_LOCK_MINUTES

    # ---- 属性 ----

    @property
    def is_locked(self) -> bool:
        """是否处于锁定状态."""
        return self._derived_key is None

    @property
    def derived_key(self) -> bytes:
        """当前会话的派生密钥（仅在解锁后可用）.

        Raises:
            RuntimeError: 如果尚未解锁。
        """
        if self._derived_key is None:
            raise RuntimeError("会话未解锁，无可用密钥")
        return self._derived_key

    @property
    def auto_lock_minutes(self) -> int:
        """自动锁定超时分钟数."""
        return self._auto_lock_minutes

    @auto_lock_minutes.setter
    def auto_lock_minutes(self, minutes: int) -> None:
        if minutes < 1:
            raise ValueError("自动锁定超时至少为 1 分钟")
        self._auto_lock_minutes = minutes

    # ---- 操作 ----

    def unlock(self, derived_key: bytes) -> None:
        """解锁会话，保存密钥到内存."""
        self._derived_key = derived_key
        now = time.time()
        self._unlock_time = now
        self._last_activity = now

    def lock(self) -> None:
        """锁定会话，清除内存中的密钥."""
        self._derived_key = None
        self._unlock_time = 0.0
        self._last_activity = 0.0

    def touch_activity(self) -> None:
        """更新最近活动时间（用户操作时调用）."""
        self._last_activity = time.time()

    def is_idle_timeout(self) -> bool:
        """检查是否超过空闲超时.

        Returns:
            True 表示已超时，应自动锁定。
        """
        if self.is_locked:
            return False
        elapsed = time.time() - self._last_activity
        return elapsed > self._auto_lock_minutes * 60
