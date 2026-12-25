from uuid import UUID


class BalanceSheet:
    """One user's position in a group."""

    def __init__(self, total_paid: float = 0, total_expense: float = 0):
        self.total_paid = total_paid         
        self.total_expense = total_expense    
        self.balance: dict[UUID, float] = {}

    @property
    def net(self) -> float:
        return round(sum(self.balance.values()), 2)

    def show(self, names: dict[UUID, str]) -> None:
        print(f"Total paid:  {self.total_paid:.2f}")
        print(f"Total share: {self.total_expense:.2f}")
        for other_id, amount in self.balance.items():
            other = names.get(other_id, str(other_id))
            if amount > 0:
                print(f"  {other} owes you {amount:.2f}")
            else:
                print(f"  You owe {other} {-amount:.2f}")
        print(f"Net: {self.net:+.2f}")
