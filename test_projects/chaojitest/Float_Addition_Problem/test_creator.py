#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Float Addition 测试数据生成脚本

import random
import sys

def generate_random_float():
    """生成随机浮点数，范围 -1e9 到 1e9，最多6位小数"""
    value = random.uniform(-1e9, 1e9)
    # 保留最多6位小数
    return round(value, random.randint(0, 6))

def generate_test_case(case_num):
    """生成单个测试用例"""
    a = generate_random_float()
    b = generate_random_float()

    # 写入输入文件
    with open(f"test_cases/{case_num}.in", 'w') as f:
        f.write(f"{a}\n{b}\n")

    # 计算并写入输出文件
    result = a + b
    with open(f"test_cases/{case_num}.out", 'w') as f:
        f.write(f"{result:.2f}\n")

    print(f"生成测试用例 {case_num}: {a} + {b} = {result:.2f}")

def generate_specific_cases():
    """生成特定的测试用例"""
    cases = [
        (1, 1.5, 2.3, 3.80),      # 基础测试
        (2, 3.14, -2.71, 0.43),   # 正负数相加
        (3, 1e9, 1e9, 2e9),       # 边界值
        (4, 0.1, 0.2, 0.30),      # 小数精度
    ]

    for case_num, a, b, expected in cases:
        with open(f"test_cases/{case_num}.in", 'w') as f:
            f.write(f"{a}\n{b}\n")
        with open(f"test_cases/{case_num}.out", 'w') as f:
            f.write(f"{expected:.2f}\n")
        print(f"生成特定测试用例 {case_num}: {a} + {b} = {expected:.2f}")

def generate_random_cases(num_cases=10, start_id=5):
    """生成随机测试用例"""
    for i in range(num_cases):
        case_num = start_id + i
        generate_test_case(case_num)

def main():
    """主函数"""
    print("Float Addition 测试数据生成脚本")
    print("=" * 40)

    # 生成特定测试用例
    print("\n生成特定测试用例:")
    generate_specific_cases()

    # 生成随机测试用例
    print("\n生成随机测试用例:")
    generate_random_cases(6, 5)

    print(f"\n共生成 {5 + 6} 个测试用例")
    print("测试用例保存在 test_cases/ 目录下")

if __name__ == "__main__":
    main()