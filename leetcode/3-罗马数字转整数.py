"""
罗马数字包含以下七种字符: I， V， X， L，C，D 和 M。

字符          数值
I             1
V             5
X             10
L             50
C             100
D             500
M             1000
例如， 罗马数字 2 写做 II ，即为两个并列的 1 。12 写做 XII ，即为 X + II 。 27 写做  XXVII, 即为 XX + V + II 。

通常情况下，罗马数字中小的数字在大的数字的右边。但也存在特例，例如 4 不写做 IIII，而是 IV。数字 1 在数字 5 的左边，所表示的数等于大数 5 减小数 1 得到的数值 4 。同样地，数字 9 表示为 IX。这个特殊的规则只适用于以下六种情况：

I 可以放在 V (5) 和 X (10) 的左边，来表示 4 和 9。
X 可以放在 L (50) 和 C (100) 的左边，来表示 40 和 90。
C 可以放在 D (500) 和 M (1000) 的左边，来表示 400 和 900。
给定一个罗马数字，将其转换成整数。
"""


class Solution:
    def romanToInt(self, s: str) -> int:
        # 定义罗马数字字符与对应数值的映射
        roman_dict = {
            'I': 1,
            'V': 5,
            'X': 10,
            'L': 50,
            'C': 100,
            'D': 500,
            'M': 1000
        }
        result = 0
        i = 0
        while i < len(s):
            # 先获取当前字符对应的数值
            current_value = roman_dict[s[i]]
            # 判断是否存在特殊情况
            if i + 1 < len(s):
                next_value = roman_dict[s[i + 1]]
                # 如果当前字符对应的数值小于下一个字符对应的数值，说明是特殊情况
                if current_value < next_value:
                    result += next_value - current_value
                    # 跳过下一个字符
                    i += 2
                    continue
            result += current_value
            i += 1
        return result


if __name__ == '__main__':
    s = Solution()
    # print(s.romanToInt("III"))
    # print(s.romanToInt("LVIII"))
    print(s.romanToInt("MCMXCIV"))

