from typing import List


class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        # 初始化变量 k 为 0，k 用于记录不等于 val 的元素的数量，同时也表示这些元素在新数组中的位置
        k = 0
        # 遍历数组 nums 中的每个元素 x
        for x in nums:
            # 检查当前元素 x 是否不等于 val
            if x != val:
                # 如果 x 不等于 val，将 x 赋值给 nums[k] 位置，即把不等于 val 的元素依次放到数组前面
                nums[k] = x
                # k 加 1，表示已经放置了一个不等于 val 的元素，同时指向下一个待放置的位置
                k += 1
        # 遍历结束后，k 的值就是数组中不等于 val 的元素的数量，返回 k
        return k


if __name__ == '__main__':
    s = Solution()
    nums = [0, 1, 2, 2, 3, 0, 4, 2]
    val = 2
    k = s.removeElement(nums, val)
    print(nums[:k])
