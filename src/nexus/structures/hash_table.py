"""Separate-chaining hash table. Invariant: each item occurs in hash(key)%capacity bucket."""

class ChainedHashTable:
    def __init__(self, capacity=8):
        self._buckets = [[] for _ in range(max(4, capacity))]
        self._size = 0

    def __len__(self): return self._size
    @property
    def capacity(self): return len(self._buckets)
    def _bucket(self, key): return self._buckets[hash(key) % len(self._buckets)]

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key: return v
        return default

    def contains(self, key): return any(k == key for k, _ in self._bucket(key))

    def set(self, key, value):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value); return False
        bucket.append((key, value)); self._size += 1
        if self._size / len(self._buckets) > 0.75: self._resize(len(self._buckets) * 2)
        return True

    def delete(self, key):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                del bucket[i]; self._size -= 1; return True
        return False

    def items(self):
        for bucket in self._buckets:
            yield from bucket

    def validate(self):
        """Raise AssertionError if bucket placement, uniqueness, or counts are invalid."""
        capacity = self.capacity
        assert capacity >= 4, "capacity must be at least four"
        assert capacity == len(self._buckets), "capacity does not match bucket count"
        assert type(self._size) is int and self._size >= 0, "size must be a non-negative integer"
        observed = 0
        keys = set()
        for bucket_index, bucket in enumerate(self._buckets):
            for item in bucket:
                assert isinstance(item, tuple) and len(item) == 2, "bucket entry must be a key/value pair"
                key, _ = item
                assert hash(key) % capacity == bucket_index, "entry is stored in the wrong bucket"
                assert key not in keys, "duplicate key found"
                keys.add(key)
                observed += 1
        assert observed == self._size, "stored entry count does not match size"
        assert self._size / capacity <= 0.75, "load factor exceeds resize threshold"
        return True

    def _resize(self, capacity):
        old = list(self.items()); self._buckets = [[] for _ in range(capacity)]
        for key, value in old: self._bucket(key).append((key, value))

