import hashlib
from array import array


class CountMinSketch:
    """
    Count-Min Sketch 구현체.

    특징:
    - 항목별 빈도를 근사 추정한다.
    - 해시 충돌 때문에 실제 빈도보다 크게 추정될 수 있다.
    - 여러 행의 카운트 중 최솟값을 추정값으로 사용한다.
    """

    def __init__(self, width: int, depth: int):
        if width <= 0:
            raise ValueError("width must be positive")
        if depth <= 0:
            raise ValueError("depth must be positive")

        self.width = width
        self.depth = depth
        self.tables = [array("I", [0]) * width for _ in range(depth)]
        self.total_count = 0

    def _hash(self, item: str, seed: int) -> int:
        value = f"{seed}:{item}".encode("utf-8")
        digest = hashlib.md5(value).hexdigest()
        return int(digest, 16) % self.width

    def add(self, item: str, count: int = 1):
        if count < 0:
            raise ValueError("count must be non-negative")

        for row in range(self.depth):
            col = self._hash(item, row)
            self.tables[row][col] += count

        self.total_count += count

    def estimate(self, item: str) -> int:
        estimates = []

        for row in range(self.depth):
            col = self._hash(item, row)
            estimates.append(self.tables[row][col])

        return min(estimates)

    def memory_bytes(self) -> int:
        """
        핵심 자료구조 기준 메모리 사용량.
        array('I')는 항목당 4바이트 unsigned int를 사용한다.
        """
        return self.width * self.depth * 4
