"""Nghiên cứu mở rộng: so sánh bộ nhớ giữa Node thường và Node dùng __slots__."""
import sys
import tracemalloc
from nhat_ky_bom import Node


class SlotNode:
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def measure_peak(node_cls, count=100_000):
    tracemalloc.start()
    head = None
    for i in range(count):
        head = node_cls(i, head)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del head
    return peak


def main():
    normal = Node(1)
    slotted = SlotNode(1)
    normal_size = sys.getsizeof(normal) + sys.getsizeof(normal.__dict__)
    slotted_size = sys.getsizeof(slotted)

    print(f"Node thường (object + __dict__): {normal_size} bytes ({sys.getsizeof(normal)} + {sys.getsizeof(normal.__dict__)})")
    print(f"SlotNode (__slots__): {slotted_size} bytes")

    peak_normal = measure_peak(Node)
    peak_slotted = measure_peak(SlotNode)
    print(f"Đỉnh tracemalloc 100.000 Node thường: {peak_normal / (1024 * 1024):.2f} MB ({peak_normal} bytes)")
    print(f"Đỉnh tracemalloc 100.000 SlotNode: {peak_slotted / (1024 * 1024):.2f} MB ({peak_slotted} bytes)")


if __name__ == "__main__":
    main()
