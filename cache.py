
from collections import OrderedDict
from threading import RLock


class LRUCache:

    def __init__(self, max_size=100):
        if max_size <= 0:
            raise ValueError("max_size must be positive")

        self.max_size = max_size
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.lock = RLock()

    def get(self, key):
        with self.lock:
            if key not in self.cache:
                self.misses += 1
                return None

            self.cache.move_to_end(key)
            self.hits += 1

            return self.cache[key]

    def put(self, key, value):
        with self.lock:
            self.cache[key] = value
            self.cache.move_to_end(key)

            if len(self.cache) > self.max_size:
                self.cache.popitem(last=False)

    def clear(self):
        with self.lock:
            self.cache.clear()

    def stats(self):
        with self.lock:
            return {
                "hits": self.hits,
                "misses": self.misses,
                "size": len(self.cache),
                "max_size": self.max_size
            }
