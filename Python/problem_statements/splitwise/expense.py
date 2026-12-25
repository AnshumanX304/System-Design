from typing import Optional
from uuid import UUID, uuid4

from Python.problem_statements.splitwise.enum import SplitType

class Expense:
    def __init__(self,name:str,amount:float,payer:UUID,participants:list[UUID],split_type:SplitType,
                 metadata:Optional[dict[UUID,float]]=None):
        self.id=uuid4()
        self.name=name
        self.amount=amount
        self.payer=payer
        self.participants=participants
        self.split_type=split_type
        self.metadata=metadata