"""Shared memory for cross-agent communication."""

class SharedMemory:
    def __init__(self):
        self._store = {}

    def store(self, key, value):
        self._store[key] = value

    def retrieve(self, key):
        return self._store.get(key)
