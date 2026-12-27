import random
from decimal import Decimal
from .domain import Transaction, TransactionStatus

SCENARIO_SIZES = {
    "consulta_intensiva": 10_000,
    "operacion_activa": 100_000,
    "analisis_por_lotes": 1_000_000,
}

def transactions(count,seed=1640,accounts=1000):
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count must be an integer")
    if count < 0:
        raise ValueError("count must be non-negative")
    if isinstance(accounts, bool) or not isinstance(accounts, int):
        raise TypeError("accounts must be an integer")
    if accounts < 2:
        raise ValueError("at least two accounts are required")
    rng=random.Random(seed); statuses=list(TransactionStatus)
    for i in range(count):
        src=rng.randrange(accounts); dst=rng.randrange(accounts-1)
        if dst>=src: dst+=1
        yield Transaction(i,src,dst,Decimal(rng.randrange(1,10_000_000))/100, rng.randrange(1_700_000_000,1_800_000_000), statuses[rng.randrange(3)],rng.randrange(10))

def generate_scenario(name, seed=1640):
    """Yield the reproducible synthetic transactions for one documented workload size."""
    try:
        count = SCENARIO_SIZES[name]
    except KeyError as exc:
        raise ValueError(f"unknown scenario: {name}") from exc
    return transactions(count, seed=seed)
