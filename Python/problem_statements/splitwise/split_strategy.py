from abc import ABC, abstractmethod
from math import isclose
from typing import Optional
from uuid import UUID


class SplitStrategy(ABC):
    """Works out how much each participant owes for one expense."""

    @abstractmethod
    def split_expense(
        self,
        amount: float,
        participants: list[UUID],
        metadata: Optional[dict[UUID, float]] = None,
    ) -> dict[UUID, float]:
        """Returns each participant's share. The shares always add up to the amount.

        metadata is the extra input a split type needs, keyed by user id:
        the percentages for PERCENTAGE, nothing for EQUAL. A new type (EXACT,
        SHARES) uses it too, so this signature never has to change.
        """

    @staticmethod
    def _validate(amount: float, participants: list[UUID]) -> None:
        if amount <= 0:
            raise ValueError("The amount must be greater than zero")
        if not participants:
            raise ValueError("An expense needs at least one participant")
        if len(set(participants)) != len(participants):
            raise ValueError("A participant is listed more than once")

    @staticmethod
    def _to_rupees(
        total_paise: int, shares: dict[UUID, int], pays_leftover: UUID
    ) -> dict[UUID, float]:
        shares[pays_leftover] += total_paise - sum(shares.values())
        return {user_id: paise / 100 for user_id, paise in shares.items()}


class EqualSplitStrategy(SplitStrategy):
    def split_expense(
        self,
        amount: float,
        participants: list[UUID],
        metadata: Optional[dict[UUID, float]] = None,
    ) -> dict[UUID, float]:
        self._validate(amount, participants)

        total_paise = round(amount * 100)
        share = total_paise // len(participants)
        shares = {user_id: share for user_id in participants}
        return self._to_rupees(total_paise, shares, pays_leftover=participants[0])


class PercentageSplitStrategy(SplitStrategy):
    def split_expense(
        self,
        amount: float,
        participants: list[UUID],
        metadata: Optional[dict[UUID, float]] = None,
    ) -> dict[UUID, float]:
        self._validate(amount, participants)

        percentages = metadata or {}
        if set(percentages) != set(participants):
            raise ValueError("Give a percentage for every participant, and only for them")
        if any(percent < 0 for percent in percentages.values()):
            raise ValueError("A percentage can't be negative")

        total_percent = sum(percentages.values())
        if not isclose(total_percent, 100, abs_tol=1e-9):
            raise ValueError(f"Percentages add up to {total_percent}, not 100")

        total_paise = round(amount * 100)
        shares = {
            user_id: int(total_paise * percentages[user_id] / 100)
            for user_id in participants
        }
        largest = max(participants, key=lambda user_id: percentages[user_id])
        return self._to_rupees(total_paise, shares, pays_leftover=largest)
