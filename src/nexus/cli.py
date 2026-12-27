from .domain import Transaction, TransactionStatus
from .engine import TransactionEngine
from decimal import Decimal

def main():
    engine=TransactionEngine()
    engine.insert(Transaction(1,101,202,Decimal('19.95'),1_740_000_000,TransactionStatus.APPROVED,3))
    engine.insert(Transaction(2,202,303,Decimal('7.50'),1_740_000_100,TransactionStatus.PENDING,1))
    print('Synthetic demo; transactions:',len(engine))
    print('Account history:',engine.account_history(202))
    print('Top 1:',engine.top_k(1))
    print('Indexes consistent:',engine.check_consistency())
if __name__=='__main__': main()
