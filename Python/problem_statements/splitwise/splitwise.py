from typing import Optional
from uuid import UUID

from Python.problem_statements.splitwise.balancesheet import BalanceSheet
from Python.problem_statements.splitwise.enum import SplitType
from Python.problem_statements.splitwise.expense import Expense
from Python.problem_statements.splitwise.group import Group
from Python.problem_statements.splitwise.payment import Payment
from Python.problem_statements.splitwise.user import User


class Splitwise:
    def __init__(self):
        self.users: dict[UUID, User] = {}
        self.groups: dict[UUID, Group] = {}

    def create_user(self, name: str) -> User:
        user = User(name)
        self.users[user.id] = user
        return user

    def create_group(self, owner_id: UUID, name: str) -> Group:
        self._get_user(owner_id)
        group = Group(name, owner_id)
        self.groups[group.id] = group
        return group

    def add_member(self, group_id: UUID, user_id: UUID) -> None:
        self._get_user(user_id)
        self._get_group(group_id).add_participant(user_id)

    def add_expense(
        self,
        group_id: UUID,
        name: str,
        payer_id: UUID,
        amount: float,
        participant_ids: list[UUID],
        split_type: SplitType,
        metadata: Optional[dict[UUID, float]] = None,
    ) -> Expense:
        expense = Expense(name, amount, payer_id, participant_ids, split_type, metadata)
        self._get_group(group_id).add_expense(expense)
        return expense

    def delete_expense(self, group_id: UUID, expense_id: UUID) -> None:
        self._get_group(group_id).delete_expense(expense_id)

    def settle_up(self, group_id: UUID, payer_id: UUID, receiver_id: UUID, amount: float) -> Payment:
        return self._get_group(group_id).settle_up(payer_id, receiver_id, amount)

    def show_balance_sheet(self, group_id: UUID, user_id: UUID) -> BalanceSheet:
        group = self._get_group(group_id)
        sheet = group.show_balance_sheet(user_id)
        print(f"{self._get_user(user_id).name}'s balance in {group.name}")
        sheet.show(self._names())
        return sheet

    def simplify_debt(self, group_id: UUID) -> list[tuple[UUID, UUID, float]]:
        group = self._get_group(group_id)
        transactions = group.simplify_debt()
        names = self._names()
        print(f"Simplified payments for {group.name}:")
        for payer_id, receiver_id, amount in transactions:
            print(f"  {names[payer_id]} pays {names[receiver_id]} {amount:.2f}")
        if not transactions:
            print("  Everyone is settled up")
        return transactions

    def _get_user(self, user_id: UUID) -> User:
        if user_id not in self.users:
            raise ValueError("No user with this id")
        return self.users[user_id]

    def _get_group(self, group_id: UUID) -> Group:
        if group_id not in self.groups:
            raise ValueError("No group with this id")
        return self.groups[group_id]

    def _names(self) -> dict[UUID, str]:
        return {user_id: user.name for user_id, user in self.users.items()}
