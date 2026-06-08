import hashlib
import math


class BloomFilter:
    """
    Bloom Filter 구현체.

    특징:
    - 원소 포함 여부를 근사적으로 판정한다.
    - False Positive는 발생할 수 있다.
    - False Negative는 발생하지 않아야 한다.
    """

    def __init__(self, bit_size: int, hash_count: int):
        if bit_size <= 0:
            raise ValueError("bit_size must be positive")
        if hash_count <= 0:
            raise ValueError("hash_count must be positive")

        self.bit_size = bit_size
        self.hash_count = hash_count
        self.bit_array = bytearray(math.ceil(bit_size / 8))
        self.inserted_count = 0

    def _hashes(self, item: str):
        """
        double hashing 방식으로 여러 개의 해시 값을 생성한다.
        hashlib를 사용해 실행 환경이 달라도 비교적 안정적인 결과를 얻는다.
        """
        item_bytes = str(item).encode("utf-8")

        hash1 = int(hashlib.md5(item_bytes).hexdigest(), 16)
        hash2 = int(hashlib.sha1(item_bytes).hexdigest(), 16)

        for i in range(self.hash_count):
            yield (hash1 + i * hash2) % self.bit_size

    def add(self, item: str):
        for index in self._hashes(item):
            byte_index = index // 8
            bit_index = index % 8
            self.bit_array[byte_index] |= 1 << bit_index
        self.inserted_count += 1

    def __contains__(self, item: str) -> bool:
        for index in self._hashes(item):
            byte_index = index // 8
            bit_index = index % 8

            if not (self.bit_array[byte_index] & (1 << bit_index)):
                return False

        return True

    def memory_bytes(self) -> int:
        """
        핵심 자료구조 기준 메모리 사용량.
        bit_array 자체 크기만 계산한다.
        """
        return len(self.bit_array)
