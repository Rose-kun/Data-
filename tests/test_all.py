import random, sys, unittest
from decimal import Decimal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from nexus import Transaction, TransactionStatus, TransactionEngine, SlowTransactionEngine
from nexus.scenarios import SCENARIO_SIZES, generate_scenario, transactions
from nexus.structures import AVLTree, ChainedHashTable

def tx(i, **kw):
    d=dict(id=i,account_from=i%17,account_to=(i+1)%17,amount=Decimal(i+1),timestamp=i%101,status=TransactionStatus.PENDING,priority=i%10); d.update(kw); return Transaction(**d)

class StructureTests(unittest.TestCase):
    def test_hash_collisions_resize_delete(self):
        h=ChainedHashTable(4)
        self.assertTrue(h.validate())
        initial=h.capacity
        for i in range(200):
            h.set(i,i*i)
            self.assertTrue(h.validate())
        self.assertEqual(len(h),200)
        self.assertGreater(h.capacity,initial)
        for i in range(200): self.assertEqual(h.get(i),i*i)
        self.assertFalse(h.set(17,-1))
        self.assertEqual(len(h),200)
        self.assertEqual(h.get(17),-1)
        self.assertTrue(h.validate())
        for i in range(0,200,2):
            self.assertTrue(h.delete(i))
            self.assertTrue(h.validate())
        self.assertEqual(len(h),100)
        for i in range(1,200,2): self.assertEqual(h.get(i),-1 if i==17 else i*i)
        self.assertFalse(h.delete(1000)); self.assertTrue(h.validate())
    def test_hash_validate_detects_corruption(self):
        h=ChainedHashTable(4); h.set(1,'a')
        h._buckets[hash(1)%h.capacity].append((1,'duplicate'))
        with self.assertRaises(AssertionError): h.validate()
        h=ChainedHashTable(4); h.set(1,'a'); h._size=2
        with self.assertRaises(AssertionError): h.validate()
        h=ChainedHashTable(4); h.set(1,'a'); h._buckets[hash(1)%4].append((2,'wrong bucket'))
        with self.assertRaises(AssertionError): h.validate()
    def test_avl_random_insert_delete_and_ranges(self):
        rng=random.Random(14); a=AVLTree(); expected={}
        keys=list(range(250)); rng.shuffle(keys)
        for k in keys: a.set(k,k); expected[k]=k; self.assertTrue(a.validate())
        rng.shuffle(keys)
        for k in keys:
            self.assertTrue(a.delete(k)); expected.pop(k); self.assertTrue(a.validate())
        self.assertEqual(a.range(10,20),[])
    def test_avl_inclusive_range(self):
        a=AVLTree()
        for k in [9,4,12,2,6,10,14,5,7]: a.set(k,k*2)
        self.assertEqual([k for k,_ in a.range(5,10)],[5,6,7,9,10])
        self.assertEqual(a.range(11,10),[])

class EngineTests(unittest.TestCase):
    def test_documented_scenario_generators_produce_exact_sizes(self):
        for name, expected_count in SCENARIO_SIZES.items():
            iterator=generate_scenario(name,seed=1640)
            first=next(iterator)
            count=1; last=first
            status_counts={status:0 for status in TransactionStatus}; status_counts[first.status]+=1
            account_ids={first.account_from,first.account_to}
            min_amount=max_amount=first.amount
            min_timestamp=max_timestamp=first.timestamp
            for last in iterator:
                count+=1; status_counts[last.status]+=1
                account_ids.update((last.account_from,last.account_to))
                min_amount=min(min_amount,last.amount); max_amount=max(max_amount,last.amount)
                min_timestamp=min(min_timestamp,last.timestamp); max_timestamp=max(max_timestamp,last.timestamp)
            self.assertEqual(count,expected_count,name)
            self.assertEqual(first.id,0)
            self.assertEqual(last.id,expected_count-1)
            self.assertNotEqual(first.account_from,first.account_to)
            self.assertEqual(len(account_ids),1000)
            self.assertTrue(Decimal('0.01')<=min_amount<=max_amount<=Decimal('99999.99'))
            self.assertTrue(1_700_000_000<=min_timestamp<=max_timestamp<1_800_000_000)
            for occurrences in status_counts.values():
                self.assertGreater(occurrences,expected_count//4)
                self.assertLess(occurrences,expected_count//2)
        with self.assertRaises(ValueError): generate_scenario("missing")
        with self.assertRaises(ValueError): list(transactions(-1))

    def test_edges_and_equivalence(self):
        for Engine in (TransactionEngine,SlowTransactionEngine):
            e=Engine(); self.assertIsNone(e.get(8)); self.assertFalse(e.delete(8)); self.assertEqual(e.date_range(1,2),[])
            e.insert(tx(1));
            with self.assertRaises(ValueError): e.insert(tx(1))
            self.assertEqual(e.top_k(0),[]); self.assertEqual(e.account_history(1),[tx(1)])
            self.assertTrue(e.update_status(1,TransactionStatus.APPROVED)); self.assertEqual(e.by_status('approved'),[tx(1,status=TransactionStatus.APPROVED)])
            self.assertTrue(e.delete(1)); self.assertEqual(len(e),0)
    def test_top_k_order_and_boundaries(self):
        for Engine in (TransactionEngine,SlowTransactionEngine):
            e=Engine()
            self.assertEqual(e.top_k(4),[])
            e.insert(tx(8,amount=Decimal('5.00')))
            e.insert(tx(3,amount=Decimal('5.00')))
            e.insert(tx(4,amount=Decimal('2.00')))
            self.assertEqual([t.id for t in e.top_k(2)],[3,8])
            self.assertEqual([t.id for t in e.top_k(10)],[3,8,4])
            self.assertEqual(e.top_k(0),[])
    def test_validation(self):
        for args in [dict(id=-1),dict(account_from=0,account_to=0),dict(amount=Decimal('0')),dict(priority=10),dict(timestamp=-1)]:
            data=dict(id=1,account_from=1,account_to=2,amount=Decimal('1'),timestamp=1); data.update(args)
            with self.assertRaises((ValueError,TypeError)): Transaction(**data)
    def test_invalid_operation_arguments_leave_state_unchanged(self):
        e=TransactionEngine(); e.insert(tx(3)); before=e.snapshot()
        for bad_id in [-1,True,'3']:
            with self.assertRaises((ValueError,TypeError)): e.get(bad_id)
            with self.assertRaises((ValueError,TypeError)): e.delete(bad_id)
        with self.assertRaises(ValueError): e.account_history(-2)
        with self.assertRaises(TypeError): e.account_history('3')
        for args in [(-1,4),(1,-1),('1',4)]:
            with self.assertRaises((ValueError,TypeError)): e.date_range(*args)
        for k in [-1,True,1.5]:
            with self.assertRaises((ValueError,TypeError)): e.top_k(k)
        with self.assertRaises(ValueError): e.by_status('unknown')
        with self.assertRaises(ValueError): e.update_status(3,'unknown')
        self.assertEqual(e.snapshot(),before); self.assertTrue(e.check_consistency())
    def test_10000_differential_operations(self):
        rng=random.Random(1640); fast=TransactionEngine(); slow=SlowTransactionEngine()
        for step in range(1,10001):
            kind=rng.choices(['insert','delete','get','range','top','history','status','update'],[15,12,17,12,10,10,8,16])[0]
            ident=rng.randrange(450)
            if kind=='insert': args=(tx(ident,account_from=(ident%39),account_to=((ident+1)%39),timestamp=rng.randrange(300),status=rng.choice(list(TransactionStatus)),amount=Decimal(rng.randrange(1,100000))/100),)
            elif kind=='delete' or kind=='get': args=(ident,)
            elif kind=='range':
                lo=rng.randrange(300); args=(lo,rng.randrange(lo,310))
            elif kind=='top': args=(rng.randrange(0,500),)
            elif kind=='history': args=(rng.randrange(39),)
            elif kind=='status': args=(rng.choice(list(TransactionStatus)),)
            else: args=(ident,rng.choice(list(TransactionStatus)))
            method={'insert':'insert','delete':'delete','get':'get','range':'date_range','top':'top_k','history':'account_history','status':'by_status','update':'update_status'}[kind]
            before=(fast.snapshot(),slow.snapshot()); responses=[]
            for engine in (fast,slow):
                try:
                    result=getattr(engine,method)(*args); responses.append(('ok',result))
                except Exception as exc: responses.append(('error',type(exc).__name__,str(exc)))
            if responses[0]!=responses[1] or fast.snapshot()!=slow.snapshot() or len(fast)!=len(slow):
                self.fail(f"differential divergence at operation {step}: {kind}{args}; replies={responses}; prior={before}; now={(fast.snapshot(),slow.snapshot())}")
            fast.check_consistency()

if __name__=='__main__': unittest.main(verbosity=2)
