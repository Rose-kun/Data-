"""AVL map with unique comparable keys and inclusive range query."""
class _Node:
    __slots__ = ("key", "value", "left", "right", "height")
    def __init__(self, key, value):
        self.key, self.value, self.left, self.right, self.height = key, value, None, None, 1

class AVLTree:
    def __init__(self): self.root = None; self._size = 0
    def __len__(self): return self._size
    @staticmethod
    def _h(n): return n.height if n else 0
    @classmethod
    def _fix(cls, n): n.height = 1 + max(cls._h(n.left), cls._h(n.right))
    @classmethod
    def _balance(cls, n): return cls._h(n.left) - cls._h(n.right)
    @classmethod
    def _right(cls, y):
        x=y.left; t=x.right; x.right=y; y.left=t; cls._fix(y); cls._fix(x); return x
    @classmethod
    def _left(cls, x):
        y=x.right; t=y.left; y.left=x; x.right=t; cls._fix(x); cls._fix(y); return y
    @classmethod
    def _rebalance(cls, n):
        cls._fix(n); b=cls._balance(n)
        if b > 1:
            if cls._balance(n.left) < 0: n.left=cls._left(n.left)
            return cls._right(n)
        if b < -1:
            if cls._balance(n.right) > 0: n.right=cls._right(n.right)
            return cls._left(n)
        return n
    def set(self, key, value):
        added=[False]
        def rec(n):
            if n is None: added[0]=True; return _Node(key,value)
            if key == n.key: n.value=value; return n
            if key < n.key: n.left=rec(n.left)
            else: n.right=rec(n.right)
            return self._rebalance(n)
        self.root=rec(self.root); self._size += int(added[0]); return added[0]
    def get(self, key, default=None):
        n=self.root
        while n:
            if key == n.key: return n.value
            n=n.left if key < n.key else n.right
        return default
    def delete(self, key):
        removed=[False]
        def rec(n):
            if n is None: return None
            if key < n.key: n.left=rec(n.left)
            elif key > n.key: n.right=rec(n.right)
            else:
                removed[0]=True
                if not n.left: return n.right
                if not n.right: return n.left
                s=n.right
                while s.left: s=s.left
                n.key,n.value=s.key,s.value
                n.right=delete_key(n.right,s.key)
            return self._rebalance(n) if n else None
        def delete_key(n,k):
            if k<n.key: n.left=delete_key(n.left,k)
            elif k>n.key: n.right=delete_key(n.right,k)
            else:
                if not n.left: return n.right
                if not n.right: return n.left
                s=n.right
                while s.left: s=s.left
                n.key,n.value=s.key,s.value; n.right=delete_key(n.right,s.key)
            return self._rebalance(n) if n else None
        self.root=rec(self.root); self._size-=int(removed[0]); return removed[0]
    def range(self, low, high):
        out=[]
        def walk(n):
            if not n: return
            if low < n.key: walk(n.left)
            if low <= n.key <= high: out.append((n.key,n.value))
            if n.key < high: walk(n.right)
        if low <= high: walk(self.root)
        return out
    def items(self): return self.range_min()
    def range_min(self):
        out=[]
        def walk(n):
            if n: walk(n.left); out.append((n.key,n.value)); walk(n.right)
        walk(self.root); return out
    def validate(self):
        def check(n, lo, hi):
            if not n: return 0,0
            assert lo is None or lo<n.key; assert hi is None or n.key<hi
            lh,lc=check(n.left,lo,n.key); rh,rc=check(n.right,n.key,hi)
            assert abs(lh-rh)<=1 and n.height==1+max(lh,rh)
            return n.height,lc+rc+1
        _,count=check(self.root,None,None); assert count==self._size
        return True
