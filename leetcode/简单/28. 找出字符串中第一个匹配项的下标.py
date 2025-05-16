"""
给你两个字符串 haystack 和 needle ，请你在 haystack 字符串中找出 needle 字符串的第一个匹配项的下标（下标从 0 开始）。
如果 needle 不是 haystack 的一部分，则返回  -1 。

示例 1：
输入：haystack = "sadbutsad", needle = "sad"
输出：0
解释："sad" 在下标 0 和 6 处匹配。
第一个匹配项的下标是 0 ，所以返回 0 。

示例 2：
输入：haystack = "leetcode", needle = "leeto"
输出：-1
解释："leeto" 没有在 "leetcode" 中出现，所以返回 -1
"""


class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n, m = len(haystack), len(needle)  # 字符串长度
        # 如果子链比母链长直接退出
        if n < m:
            return -1
        # 依次遍历母链
        for i in range(n):
            tag = 1  # tag用于区分是匹配成功还是匹配失败跳出的循环
            # 依次遍历子链
            for j in range(m):
                # 防止遍历母链时越界
                if i < n:
                    # 依次比照各元素
                    if haystack[i] == needle[j]:
                        i += 1
                        continue
                    else:
                        tag = 0
                        break
                else:
                    tag = 0
                    break
            if tag == 1:
                print(i - m)
                return i - m
        return -1


if __name__ == '__main__':
    s = Solution()
    print(s.strStr("sabutsad", "sad"))
