"""
9. 回文数
给你一个整数 x ，如果 x 是一个回文整数，返回 true ；否则，返回 false 。

回文数是指正序（从左向右）和倒序（从右向左）读都是一样的整数。
"""


class Solution:
    # 方法一
    def isPalindrome(self, x: int) -> bool:
        # 首先处理一些明显不是回文数的情况
        # 如果 x 是负数，因为负数前面有负号，正序和倒序肯定不同，所以不是回文数
        # 如果 x 末尾是 0 但本身不是 0，例如 120，倒序后是 021，也不是回文数
        if x < 0 or (x % 10 == 0 and x != 0):
            return False
        # 用于存储反转后的部分数字
        reverse = 0
        # 当 x 大于 reverse 时，继续反转 x 的数字
        while x > reverse:
            # 将 reverse 乘以 10 并加上 x 的最后一位数字，实现反转操作
            reverse = reverse * 10 + x % 10
            # 去掉 x 的最后一位数字
            x //= 10
        # 判断是否为回文数
        # 如果 x 和 reverse 相等，说明是回文数，例如 1221，反转后一半是 12，x 也是 12
        # 如果 x 和 reverse 去掉最后一位后相等，也说明是回文数，例如 12321，反转后一半是 123，x 是 12
        return x == reverse or x == reverse // 10

    # 方法二：转换为字符串，使用切片
    def isPalindrome2(self, x: int) -> bool:
        return str(x) == str(x)[::-1]


if __name__ == '__main__':
    s = Solution()
    print(s.isPalindrome2(122221))
