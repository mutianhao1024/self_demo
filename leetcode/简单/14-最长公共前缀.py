"""
编写一个函数来查找字符串数组中的最长公共前缀。

如果不存在公共前缀，返回空字符串 ""。
"""
from typing import List


class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        if not strs:
            return ""
        # 确定最短字符串的长度，因为公共前缀长度不会超过最短字符串
        min_length = min(len(s) for s in strs)
        prefix = ""
        # 遍历每个字符位置
        for i in range(min_length):
            # 获取第一个字符串在该位置的字符
            current_char = strs[0][i]
            # 遍历数组中的每个字符串
            for string in strs[1:]:
                # 如果该位置的字符与第一个字符串对应位置字符不同
                if string[i] != current_char:
                    return prefix
            # 如果所有字符串在该位置字符相同，添加到公共前缀
            prefix += current_char
        return prefix


if __name__ == '__main__':
    s = Solution()
    print(s.longestCommonPrefix(["flower", "flow", "flight"]))
    # print(s.longestCommonPrefix(["dog", "racecar", "car"]))
