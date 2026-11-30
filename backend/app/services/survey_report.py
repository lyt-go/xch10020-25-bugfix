"""勘察报告领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.store import store

# 质量审查里代表整改未闭环的状态；还必须同时满足记录自身的 pending 标记。
RECTIFICATION_STATUS = "需整改"
# 报告与审查记录之间用于精确接续的关联字段，避免同报告号跨项目串改。
LINK_FIELDS = ("所属项目", "报告编号", "报告章节")


class SurveyReportService(BaseModuleService):
    MODULE = "survey_report"
    ENTITY = "报告编制"
    OPERATION_TERM = "提交校核"
    ACTION_HOLD = None
    LIST_FIELDS = ["报告编号", "所属项目", "报告章节", "编写人", "校核人", "审定人", "报告状态", "备注说明"]
    REQUIRED_FIELDS = ["报告编号", "所属项目", "报告章节"]
    STATUS_ORDER = ["编写中", "待校核", "待审定", "已发布"]
    ACTION_RULES = {"提交校核": "待校核", "审定通过": "待审定", "批准发布": "已发布"}
    NEGATIVE_ACTIONS = []

    @staticmethod
    def _same_link(report_row: dict[str, Any], review_row: dict[str, Any]) -> bool:
        """同一份章稿才算关联：项目、报告编号、章节必须全部一致。"""
        return all(
            str(report_row.get(field) or "").strip()
            == str(review_row.get(field) or "").strip()
            and str(review_row.get(field) or "").strip() != ""
            for field in LINK_FIELDS
        )

    def rectification_queue(
        self,
        report_no: str | None = None,
        *,
        project: str | None = None,
        chapter: str | None = None,
    ) -> list[dict[str, Any]]:
        """报告校核接续：读取质量审查中实际仍待处理的整改记录。

        只返回状态为「需整改」且 pending 仍为真的审查记录；已签署通过或被
        再次退回后关闭的旧条目不靠状态名称复活。可按报告编号定位，并以
        所属项目、报告章节做精确隔离，同报告号的其他项目不受影响。
        """
        report_rows = store.rows(self.MODULE)
        review_rows = store.rows("quality_check")

        scope = [
            row for row in report_rows
            if (report_no is None or str(row.get("报告编号") or "").strip() == report_no.strip())
            and (project is None or str(row.get("所属项目") or "").strip() == project.strip())
            and (chapter is None or str(row.get("报告章节") or "").strip() == chapter.strip())
        ]
        linked: list[dict[str, Any]] = []
        for report_row in scope:
            for review_row in review_rows:
                if not self._same_link(report_row, review_row):
                    continue
                if review_row.get("status") != RECTIFICATION_STATUS:
                    continue
                # 以实际持久化的待办标记为准，而不是仅凭状态名称推断。
                if review_row.get("pending") is not True:
                    continue
                linked.append(dict(review_row))
        return linked
