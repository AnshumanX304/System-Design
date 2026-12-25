from uuid import UUID, uuid4


class Payment:

    def __init__(self, payer: UUID, receiver: UUID, amount: float):
        self.id = uuid4()
        self.payer = payer
        self.receiver = receiver
        self.amount = amount
