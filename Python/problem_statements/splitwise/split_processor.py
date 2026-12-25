from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from Python.problem_statements.splitwise.split_strategy import (
    EqualSplitStrategy,
    PercentageSplitStrategy,
    SplitStrategy
)

if TYPE_CHECKING:
    # Imported only for the type hint. A real import would start a circular
    # import as soon as expense.py imports SplitProcessor.
    from Python.problem_statements.splitwise.expense import Expense


class SplitProcessor:

    def __init__(self):
        self.split_strategy_map: dict[str, SplitStrategy] = {
            "equal": EqualSplitStrategy(),
            "percentage": PercentageSplitStrategy()
        }

    def split_expense(self, expense: Expense) -> dict[UUID, float]:

        if expense.split_type.value not in self.split_strategy_map:
            raise ValueError(f"Invalid split type: {expense.split_type}")

        strategy = self.split_strategy_map[expense.split_type.value]
        return strategy.split_expense(expense.amount, expense.participants, expense.metadata)
