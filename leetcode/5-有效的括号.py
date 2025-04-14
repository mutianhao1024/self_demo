class Solution:
    def isValid(self, s: str) -> bool:
        stack = []
        # 定义左右括号的映射关系
        mapping = {')': '(', '}': '{', ']': '['}

        for char in s:
            if char in mapping.values():
                # 遇到左括号，将其压入栈中
                stack.append(char)
            elif char in mapping.keys():
                if not stack or stack.pop() != mapping[char]:
                    # 遇到右括号，检查栈顶元素是否匹配
                    return False

        # 遍历结束后，栈为空则字符串有效
        return len(stack) == 0


if __name__ == '__main__':
    s = "()"
    s1 = "()[]{}"
    s2 = "(]"
    s3 = "([])"
    solution = Solution()
    # print(solution.isValid(s))
    print(solution.isValid(s1))
    # print(solution.isValid(s2))
    # print(solution.isValid(s3))
