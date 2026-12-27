from __future__ import annotations
import argparse, csv, random, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src')); sys.path.insert(0,str(ROOT/'benchmarks'))
from nexus.scenarios import transactions
from nexus.structures import AVLTree
from candidates import date_avl,date_sorted_sequence,top_heap,top_full_sort

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--sizes',default='1000,10000,100000,1000000'); ap.add_argument('--repeats',type=int,default=3); ap.add_argument('--seed',type=int,default=1640); ap.add_argument('--output',default=str(ROOT/'results/csv/benchmarks.csv')); args=ap.parse_args()
    rows=[]
    for n in map(int,args.sizes.split(',')):
        data=list(transactions(n,args.seed)); ordered=sorted(data,key=lambda t:(t.timestamp,t.id)); tree=AVLTree()
        for t in data: tree.set((t.timestamp,t.id),t)
        keys=[(t.timestamp,t.id) for t in ordered]
        for scenario,lo,hi in [('selective_window',1_740_000_000,1_740_010_000),('broad_window',1_700_000_000,1_800_000_000)]:
            assert date_avl(tree,lo,hi)==date_sorted_sequence(ordered,keys,lo,hi)
            for operation,candidate,fn in [('date_range','avl',lambda:date_avl(tree,lo,hi)),('date_range','sorted_array',lambda:date_sorted_sequence(ordered,keys,lo,hi))]:
                for rep in range(1,args.repeats+1):
                    start=time.perf_counter(); result=fn(); elapsed=time.perf_counter()-start
                    rows.append([operation,candidate,scenario,n,rep,elapsed,'seconds',args.seed,len(result)])
        for scenario,k in [('small_k',min(10,n)),('large_k',max(1,n//2))]:
            assert top_heap(data,k)==top_full_sort(data,k)
            for operation,candidate,fn in [('top_k','heap_selection',lambda k=k:top_heap(data,k)),('top_k','full_sort',lambda k=k:top_full_sort(data,k))]:
                for rep in range(1,args.repeats+1):
                    start=time.perf_counter(); result=fn(); elapsed=time.perf_counter()-start
                    rows.append([operation,candidate,scenario,n,rep,elapsed,'seconds',args.seed,len(result)])
        print(f'completed n={n}',flush=True)
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['operation','candidate','scenario','size','repetition','elapsed','unit','seed','result_count']); w.writerows(rows)
    print(f'wrote {len(rows)} measurements to {out}')
if __name__=='__main__': main()
