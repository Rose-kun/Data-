"""Benchmark candidates: AVL vs maintained sorted sequence; heap selection vs full sort."""
import bisect, heapq

def date_avl(tree, low, high):
    return [value for _,value in tree.range((low,-1),(high,float("inf")))]

def date_sorted_sequence(rows, keys, low, high):
    # Candidate assumes a date-sorted array maintained by insertion (O(n) shifting).
    left=bisect.bisect_left(keys,(low,-1)); right=bisect.bisect_right(keys,(high,float("inf")))
    return rows[left:right]

def top_heap(rows,k):
    return heapq.nsmallest(k,rows,key=lambda t:(-t.amount,t.id))

def top_full_sort(rows,k):
    return sorted(rows,key=lambda t:(-t.amount,t.id))[:k]
