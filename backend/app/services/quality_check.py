"""质量审查领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService

# 仍需继续办理的审查状态：退回后的整改项没有关闭，必须保持待办。
PENDING_STATUSES = frozenset({"待审查", "审查中", "需整改"})
# 标记为异常的审查状态：存在不符合项、等待整改的记录计入异常量。
ABNORMAL_STATUSES = frozenset({"需整改"})


class QualityCheckService(BaseModuleService):
    MODULE = "quality_check"
    ENTITY = "审查记录"
    OPERATION_TERM = "开始审查"
    ACTION_HOLD = None
    LIST_FIELDS = [
        "审查对象", "审查类型", "审查标准", "审查结论", "不符合项", "审查人", "审查日期",
        "报告编号", "所属项目", "报告章节", "备注说明",
    ]
    REQUIRED_FIELDS = ["审查对象", "审查类型", "审查标准"]
    STATUS_ORDER = ["待审查", "审查中", "已通过", "需整改"]
    ACTION_RULES = {"开始审查": "审查中", "签署意见": "已通过", "退回整改": "需整改"}
    NEGATIVE_ACTIONS = ["退回整改"]
    PENDING_STATUSES = PENDING_STATUSES
    ABNORMAL_STATUSES = ABNORMAL_STATUSES
