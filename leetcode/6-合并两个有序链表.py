class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def mergeTwoLists(self, l1: ListNode, l2: ListNode) -> ListNode:
        if l1 is None:
            return l2
        elif l2 is None:
            return l1
        elif l1.val < l2.val:
            l1.next = self.mergeTwoLists(l1.next, l2)
            return l1
        else:
            l2.next = self.mergeTwoLists(l1, l2.next)
            return l2


# 将列表转换为链表
def list_to_linked_list(lst):
    dummy = ListNode(0)
    current = dummy
    for val in lst:
        current.next = ListNode(val)
        current = current.next
    return dummy.next


# 将链表转换为列表，方便打印结果
def linked_list_to_list(head):
    result = []
    current = head
    while current:
        result.append(current.val)
        current = current.next
    return result


if __name__ == "__main__":
    l1 = [1, 2, 4]
    l2 = [1, 3, 4]
    # 将列表转换为链表
    linked_list_1 = list_to_linked_list(l1)
    linked_list_2 = list_to_linked_list(l2)
    solution = Solution()
    merged_list = solution.mergeTwoLists(linked_list_1, linked_list_2)
    # 将合并后的链表转换为列表并打印
    print(linked_list_to_list(merged_list))
