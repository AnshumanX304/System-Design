"""Splitwise demo: a Goa trip with four friends.

Run from the repo root (System-Design/):
    python3 -m Python.problem_statements.splitwise.client
"""
from Python.problem_statements.splitwise.enum import SplitType
from Python.problem_statements.splitwise.splitwise import Splitwise


def try_to(action: str, call) -> None:
    try:
        call()
        print(f"  {action}: accepted")
    except ValueError as error:
        print(f"  {action}: rejected ({error})")


def main() -> None:
    app = Splitwise()

    print("1. Create users and a group")
    asha = app.create_user("Asha")
    bala = app.create_user("Bala")
    chetan = app.create_user("Chetan")
    divya = app.create_user("Divya")
    outsider = app.create_user("Esha")

    trip = app.create_group(asha.id, "Goa Trip")
    for friend in (bala, chetan, divya):
        app.add_member(trip.id, friend.id)

    print("\n2. Add expenses")
    app.add_expense(trip.id, "Hotel", asha.id, 1200,
                    [asha.id, bala.id, chetan.id, divya.id], SplitType.EQUAL)
    app.add_expense(trip.id, "Dinner", bala.id, 800,
                    [asha.id, bala.id, chetan.id], SplitType.PERCENTAGE,
                    {asha.id: 25, bala.id: 25, chetan.id: 50})
    cab = app.add_expense(trip.id, "Cab", chetan.id, 300,
                          [bala.id, chetan.id, divya.id], SplitType.EQUAL)
    print("  Hotel 1200 (Asha paid, equal), Dinner 800 (Bala paid, 25/25/50), Cab 300 (Chetan paid, equal)")

    print("\n3. Bad expenses are rejected")
    try_to("Percentages adding up to 90", lambda: app.add_expense(
        trip.id, "Snacks", asha.id, 100, [asha.id, bala.id], SplitType.PERCENTAGE,
        {asha.id: 50, bala.id: 40}))
    try_to("Participant outside the group", lambda: app.add_expense(
        trip.id, "Snacks", asha.id, 100, [asha.id, outsider.id], SplitType.EQUAL))
    try_to("Amount of 0", lambda: app.add_expense(
        trip.id, "Snacks", asha.id, 0, [asha.id, bala.id], SplitType.EQUAL))

    print("\n4. Balance sheets")
    for friend in (asha, bala, chetan, divya):
        print()
        app.show_balance_sheet(trip.id, friend.id)

    print("\n5. Simplify debts")
    app.simplify_debt(trip.id)

    print("\n6. Divya pays Asha 200")
    app.settle_up(trip.id, divya.id, asha.id, 200)
    app.show_balance_sheet(trip.id, divya.id)

    print("\n7. Delete the Cab expense")
    app.delete_expense(trip.id, cab.id)
    app.show_balance_sheet(trip.id, chetan.id)

    print("\n8. Simplify debts again")
    app.simplify_debt(trip.id)


if __name__ == "__main__":
    main()
