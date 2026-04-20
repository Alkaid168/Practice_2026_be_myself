// Float Addition 题解代码
// 题目: 浮点数加法
// 算法: 基础运算
// 时间复杂度: O(1)
// 空间复杂度: O(1)

#include <bits/stdc++.h>
using namespace std;

int main() {
    // 方法1: 使用C风格的printf/scanf（推荐，速度快）
    /*
    double a, b;
    scanf("%lf%lf", &a, &b);
    printf("%.2lf\n", a + b);
    */

    // 方法2: 使用C++风格的cin/cout（更易读）
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    double a, b;
    cin >> a >> b;

    // 保留两位小数输出
    cout << fixed << setprecision(2) << a + b << endl;

    return 0;
}

/*
代码说明：
1. 使用 double 类型存储浮点数，保证精度
2. 两种方法均可：
   - C风格：使用 scanf/printf，速度较快
   - C++风格：使用 cin/cout，代码更清晰
3. 输出保留两位小数：
   - printf: "%.2lf" 格式
   - cout: fixed + setprecision(2)
4. 输入时两个数可以在一行或用空格/换行分隔

注意事项：
1. 浮点数相加可能存在微小精度误差，但本题数据范围内可接受
2. 输出必须严格保留两位小数（如 3.80 而不是 3.8）
3. 如果使用C++风格，建议关闭同步以加快速度
*/