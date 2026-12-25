import heapq
import threading
from collections import defaultdict
from uuid import UUID, uuid4

from Python.problem_statements.splitwise.balancesheet import BalanceSheet
from Python.problem_statements.splitwise.expense import Expense
from Python.problem_statements.splitwise.payment import Payment
from Python.problem_statements.splitwise.split_processor import SplitProcessor


class Group:
    def __init__(self,name:str,owner:UUID):
        self.id=uuid4()
        self.name=name
        self.participants:list[UUID]=[owner]   # the owner is a member too
        self.owner=owner
        self.expenses:list[Expense]=[]
        self.payments:list[Payment]=[]
        self.balancesheet:dict[UUID,BalanceSheet]={}
        self.split_processor=SplitProcessor()
        # One lock per group: guards participants, expenses and payments.
        self._lock=threading.Lock()

    def add_participant(self,user_id:UUID):
        with self._lock:
            if user_id in self.participants:
                raise ValueError("Partiipant already in the group")
            self.participants.append(user_id)
        print("Participant added successfully !!")

    def add_expense(self,expense:Expense):
        if expense.amount<=0:
            raise ValueError("An expense should be greater than zero !")
        self.split_processor.split_expense(expense)
        with self._lock:
            if any(user_id not in self.participants for user_id in [expense.payer, *expense.participants]):
                raise ValueError("The payer and all participants must be in this group")
            self.expenses.append(expense)

    def delete_expense(self, expense_id: UUID) -> None:
        with self._lock:
            for expense in self.expenses:
                if expense.id == expense_id:
                    self.expenses.remove(expense)
                    return
        raise ValueError("No expense with this id in the group")

    def settle_up(self, payer: UUID, receiver: UUID, amount: float) -> Payment:
        if payer == receiver:
            raise ValueError("A user can't pay themselves")
        if amount <= 0:
            raise ValueError("A payment should be greater than zero")
        with self._lock:
            if payer not in self.participants or receiver not in self.participants:
                raise ValueError("Both users must be in this group")
            payment = Payment(payer, receiver, amount)
            self.payments.append(payment)
        return payment


    def show_balance_sheet(self, user_id: UUID) -> BalanceSheet:
        sheet = BalanceSheet()
        with self._lock:
            if user_id not in self.participants:
                raise ValueError("User is not in this group")

            for expense in self.expenses:
                shares = self.split_processor.split_expense(expense)

                if expense.payer == user_id:
                    sheet.total_paid += expense.amount
                sheet.total_expense += shares.get(user_id, 0)

                for participant_id, share in shares.items():
                    if participant_id == expense.payer:
                        continue
                    if expense.payer == user_id:
                        sheet.balance[participant_id] = sheet.balance.get(participant_id, 0) + share
                    elif participant_id == user_id:
                        sheet.balance[expense.payer] = sheet.balance.get(expense.payer, 0) - share

            for payment in self.payments:
                if payment.payer == user_id:
                    sheet.balance[payment.receiver] = sheet.balance.get(payment.receiver, 0) + payment.amount
                elif payment.receiver == user_id:
                    sheet.balance[payment.payer] = sheet.balance.get(payment.payer, 0) - payment.amount

        sheet.total_paid = round(sheet.total_paid, 2)
        sheet.total_expense = round(sheet.total_expense, 2)
        sheet.balance = {
            other_id: round(amount, 2)
            for other_id, amount in sheet.balance.items()
            if round(amount, 2) != 0
        }
        return sheet

    def simplify_debt(self) -> list[tuple[UUID, UUID, float]]:
        """Returns the payments that settle the whole group, as (payer, receiver, amount).

        Greedy: the person who owes the most pays the person who is owed the most,
        as much as one of them needs. Repeat until everyone is at 0.

        Example (the Goa trip):
            Hotel  1200 paid by A, split equally between A, B, C, D
            Dinner  800 paid by B, split A 25%, B 25%, C 50%
            Cab     300 paid by C, split equally between B, C, D

            Nets: A +700, B +200, C -500, D -400   (+ is owed money, - owes money)
            Paying each debt separately would take 5 payments:
                B->A 100, C->A 300, D->A 300, C->B 300, D->C 100

            Round 1: biggest debtor C (500), biggest creditor A (700)
                     C pays A 500   ->  C is done, A is still owed 200
            Round 2: biggest debtor D (400), biggest creditor A or B (both 200)
                     D pays B 200   ->  B is done, D still owes 200
            Round 3: D (200) and A (200)
                     D pays A 200   ->  both done

            Result: 3 payments instead of 5.

        It never needs more than (members - 1) payments. It isn't always the true
        minimum, but finding that is NP-hard, so greedy is the usual answer.
        """
        # Step 1: each member's net, in paise. Goa trip: {A: 70000, B: 20000, C: -50000, D: -40000}
        # Only this step reads the group's data, so only it needs the lock.
        with self._lock:
            net = self._net_balances_in_paise()

        # Step 2: split into two heaps, so the biggest on each side is always on top.
        # heapq is a min-heap (smallest pops first), so creditors are stored negated:
        #   creditors = [(-70000, A), (-20000, B)]   -> A pops first, A is owed the most
        #   debtors   = [(-50000, C), (-40000, D)]   -> C pops first, C owes the most
        # The user id is the tie-breaker when two amounts are equal.
        creditors = [(-paise, user_id) for user_id, paise in net.items() if paise > 0]
        debtors = [(paise, user_id) for user_id, paise in net.items() if paise < 0]
        heapq.heapify(creditors)
        heapq.heapify(debtors)

        # Step 3: match the biggest debtor with the biggest creditor until one side runs out.
        # (Both sides run out together, because the nets add up to 0.)
        transactions = []
        while creditors and debtors:
            credit, creditor = heapq.heappop(creditors)    # Round 1: (-70000, A)
            debt, debtor = heapq.heappop(debtors)          # Round 1: (-50000, C)

            # Pay as much as the smaller side needs: min(70000, 50000) = 50000
            amount = min(-credit, -debt)
            transactions.append((debtor, creditor, amount / 100))   # C pays A 500.00

            # Whoever still has a balance goes back in the heap with what's left.
            # A was owed 70000 and got 50000, so A goes back as (-20000, A).
            if -credit > amount:
                heapq.heappush(creditors, (credit + amount, creditor))
            # C owed 50000 and paid 50000, so C is done and isn't pushed back.
            if -debt > amount:
                heapq.heappush(debtors, (debt + amount, debtor))
        return transactions

    def _net_balances_in_paise(self) -> dict[UUID, int]:
        """Each member's net position, in whole paise: + means they're owed, - means they owe.

        Counting in paise (whole numbers) avoids float leftovers that would turn into
        a 0.00 payment at the end. The nets of all members always add up to 0.

        Example: the Hotel (1200 paid by A, split 300 each between A, B, C, D) adds
            A: +120000 (paid) - 30000 (own share) = +90000
            B, C, D: -30000 each
        A payment "D pays A 200" adds D: +20000 (owes less), A: -20000 (owed less).

        The caller must already hold self._lock. It doesn't take the lock itself,
        because threading.Lock can't be taken twice by the same thread: that deadlocks.
        """
        net: dict[UUID, int] = defaultdict(int)
        for expense in self.expenses:
            net[expense.payer] += round(expense.amount * 100)
            for user_id, share in self.split_processor.split_expense(expense).items():
                net[user_id] -= round(share * 100)
        for payment in self.payments:
            net[payment.payer] += round(payment.amount * 100)
            net[payment.receiver] -= round(payment.amount * 100)
        return net
        





    

    

    