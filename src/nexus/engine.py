"""Optimized indexed engine and deliberately simple list-based reference engine."""
import heapq
from .domain import Transaction, TransactionStatus
from .structures import ChainedHashTable, AVLTree

class TransactionEngine:
    """Own hash index, date AVL, account/status indexes, and dense sequence."""
    def __init__(self):
        self._rows=[]; self._positions=ChainedHashTable(); self._by_id=ChainedHashTable()
        self._dates=AVLTree(); self._accounts=ChainedHashTable(); self._states=ChainedHashTable()
        for state in TransactionStatus: self._states.set(state,set())
    def __len__(self): return len(self._rows)
    def insert(self, tx: Transaction):
        if not isinstance(tx,Transaction): raise TypeError("tx must be a Transaction")
        if self._by_id.contains(tx.id): raise ValueError(f"duplicate transaction id: {tx.id}")
        pos=len(self._rows); self._rows.append(tx); self._positions.set(tx.id,pos); self._by_id.set(tx.id,tx)
        self._dates.set((tx.timestamp,tx.id),tx.id)
        for account in (tx.account_from,tx.account_to):
            ids=self._accounts.get(account)
            if ids is None: ids=set(); self._accounts.set(account,ids)
            ids.add(tx.id)
        self._states.get(tx.status).add(tx.id)
        return tx
    @staticmethod
    def _validate_id(transaction_id):
        if isinstance(transaction_id,bool) or not isinstance(transaction_id,int): raise TypeError("transaction_id must be integer")
        if transaction_id < 0: raise ValueError("transaction_id must be non-negative")
    @staticmethod
    def _validate_account_id(account_id):
        if isinstance(account_id,bool) or not isinstance(account_id,int): raise TypeError("account_id must be integer")
        if account_id < 0: raise ValueError("account_id must be non-negative")
    def get(self, transaction_id):
        self._validate_id(transaction_id)
        return self._by_id.get(transaction_id)
    def delete(self, transaction_id):
        self._validate_id(transaction_id)
        tx=self._by_id.get(transaction_id)
        if tx is None: return False
        pos=self._positions.get(transaction_id); last=self._rows[-1]
        if pos != len(self._rows)-1:
            self._rows[pos]=last; self._positions.set(last.id,pos)
        self._rows.pop(); self._positions.delete(transaction_id); self._by_id.delete(transaction_id)
        self._dates.delete((tx.timestamp,tx.id))
        for account in (tx.account_from,tx.account_to):
            ids=self._accounts.get(account); ids.remove(tx.id)
            if not ids: self._accounts.delete(account)
        self._states.get(tx.status).remove(tx.id)
        return True
    def date_range(self, start, end):
        self._validate_range(start,end)
        return [self._by_id.get(txid) for _,txid in self._dates.range((start,-1),(end,float("inf")))]
    @staticmethod
    def _validate_range(start,end):
        if isinstance(start,bool) or not isinstance(start,int) or isinstance(end,bool) or not isinstance(end,int): raise TypeError("range bounds must be integers")
        if start<0 or end<0: raise ValueError("range bounds must be non-negative")
    def top_k(self,k):
        if isinstance(k,bool) or not isinstance(k,int): raise TypeError("k must be an integer")
        if k<0: raise ValueError("k must be non-negative")
        return heapq.nsmallest(k,self._rows,key=lambda t:(-t.amount,t.id))
    def account_history(self,account_id):
        self._validate_account_id(account_id)
        return sorted((self._by_id.get(i) for i in self._accounts.get(account_id,set())),key=lambda t:(t.timestamp,t.id))
    def by_status(self,status):
        status=TransactionStatus(status)
        return sorted((self._by_id.get(i) for i in self._states.get(status,set())),key=lambda t:t.id)
    def update_status(self,transaction_id,status):
        self._validate_id(transaction_id)
        status=TransactionStatus(status)
        tx=self.get(transaction_id)
        if tx is None: return False
        if tx.status==status: return True
        updated=Transaction(tx.id,tx.account_from,tx.account_to,tx.amount,tx.timestamp,status,tx.priority)
        self._states.get(tx.status).remove(tx.id); self._states.get(status).add(tx.id)
        self._by_id.set(tx.id,updated); self._rows[self._positions.get(tx.id)]=updated
        return True
    def snapshot(self): return sorted(self._rows,key=lambda t:t.id)
    def check_consistency(self):
        assert self._positions.validate() and self._by_id.validate()
        assert self._accounts.validate() and self._states.validate()
        assert len(self._rows)==len(self._by_id)==len(self._positions)==len(self._dates)
        assert self._dates.validate()
        for pos,tx in enumerate(self._rows):
            assert self._positions.get(tx.id)==pos and self._by_id.get(tx.id)==tx
            assert self._dates.get((tx.timestamp,tx.id))==tx.id
            assert tx.id in self._accounts.get(tx.account_from,set()) and tx.id in self._accounts.get(tx.account_to,set())
            assert tx.id in self._states.get(tx.status)
        for account,ids in self._accounts.items():
            for txid in ids:
                tx=self.get(txid); assert tx and account in (tx.account_from,tx.account_to)
        for state,ids in self._states.items():
            for txid in ids: assert self.get(txid).status==state
        return True

class SlowTransactionEngine:
    """Reference implementation: a plain list and linear scans only."""
    def __init__(self): self._rows=[]
    def __len__(self): return len(self._rows)
    def insert(self,tx):
        if not isinstance(tx,Transaction): raise TypeError("tx must be a Transaction")
        if self.get(tx.id) is not None: raise ValueError(f"duplicate transaction id: {tx.id}")
        self._rows.append(tx); return tx
    def get(self,transaction_id):
        TransactionEngine._validate_id(transaction_id)
        for tx in self._rows:
            if tx.id==transaction_id: return tx
        return None
    def delete(self,transaction_id):
        TransactionEngine._validate_id(transaction_id)
        for i,tx in enumerate(self._rows):
            if tx.id==transaction_id: self._rows.pop(i); return True
        return False
    def date_range(self,start,end):
        TransactionEngine._validate_range(start,end)
        return sorted((t for t in self._rows if start<=t.timestamp<=end),key=lambda t:(t.timestamp,t.id))
    def top_k(self,k):
        if isinstance(k,bool) or not isinstance(k,int): raise TypeError("k must be an integer")
        if k<0: raise ValueError("k must be non-negative")
        return sorted(self._rows,key=lambda t:(-t.amount,t.id))[:k]
    def account_history(self,account_id):
        TransactionEngine._validate_account_id(account_id)
        return sorted((t for t in self._rows if account_id in (t.account_from,t.account_to)),key=lambda t:(t.timestamp,t.id))
    def by_status(self,status):
        status=TransactionStatus(status)
        return sorted((t for t in self._rows if t.status==status),key=lambda t:t.id)
    def update_status(self,transaction_id,status):
        TransactionEngine._validate_id(transaction_id)
        status=TransactionStatus(status)
        for i,tx in enumerate(self._rows):
            if tx.id==transaction_id:
                self._rows[i]=Transaction(tx.id,tx.account_from,tx.account_to,tx.amount,tx.timestamp,status,tx.priority); return True
        return False
    def snapshot(self): return sorted(self._rows,key=lambda t:t.id)
