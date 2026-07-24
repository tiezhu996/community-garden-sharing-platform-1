from enum import Enum


class PlotStatus(str, Enum):
    """地块状态，前后端一致使用这三个值。"""

    AVAILABLE = "available"  # 空闲，可申请认养
    LOCKED = "locked"        # 已锁定（提交申请后先进入锁定态）
    ADOPTED = "adopted"      # 已认养


PLOT_STATUS_VALUES = tuple(status.value for status in PlotStatus)

# 面积统一使用平方米（square meter）作为单位。
AREA_UNIT = "m2"
