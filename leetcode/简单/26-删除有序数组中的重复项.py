from typing import List


class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        # 初始化 k 为 1，因为数组的第一个元素必然是不重复的，所以不重复元素的初始数量为 1
        k = 1
        # 从数组的第二个元素开始遍历，索引为 1
        for i in range(1, len(nums)):
            # 检查当前元素 nums[i] 是否和它前一个元素 nums[i - 1] 不相等
            if nums[i] != nums[i - 1]:  # nums[i] 不是重复项
                # 如果不相等，说明 nums[i] 是一个新的不重复元素
                # 将这个不重复元素放到索引为 k 的位置
                nums[k] = nums[i]  # 保留 nums[i]
                # k 指针向后移动一位，准备存放接下来可能出现的不重复元素
                k += 1
        # 遍历结束后，k 的值就是数组中不重复元素的数量
        print(nums[:k])
        return k

    def removeDuplicates2(self, nums: List[int]) -> int:
        # 创建一个空列表，用于存储不重复的元素
        new_nums = []
        # 遍历原始列表
        for num in nums:
            # 检查当前元素是否已经存在于新列表中
            if num not in new_nums:
                # 如果不存在，则添加到新列表中
                new_nums.append(num)
        # 将新列表赋给原始列表
        nums[:] = new_nums
        return len(new_nums)


if __name__ == '__main__':
    s = Solution()
    print(s.removeDuplicates([0, 0, 1, 1, 1, 2, 2, 3, 3, 4]))
    print(s.removeDuplicates2([0, 0, 1, 1, 1, 2, 2, 3, 3, 4]))
