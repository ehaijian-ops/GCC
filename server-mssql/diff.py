#!/usr/bin/env python
# -*- coding:utf-8 -*-
# Author: Super Junior
# Email: easelify@gmail.com
# Time: 2024/4/16 22:30

import pandas as pd
from pandas import DataFrame

name = '1月'
optype = '门诊'  # 门诊 or 住院

# 读取第一个Excel文件
df1 = pd.read_excel(f'./runtime/manual/{name}{optype}.xlsx')

# 读取第二个Excel文件
df2 = pd.read_excel(f'./runtime/report/{name}{optype}.xlsx')

# 合并两个DataFrame，保留所有列
merged_df: DataFrame = pd.merge(df1, df2, on='num', suffixes=('_df1', '_df2'), how='outer')


# 创建新列来标记要检查的列是否相同
def compare_columns1(row):
    if row['开单科室'] == row['cDeptName_df2']:
        return True
    equal_pairs = [
        ['消化内科', '消化内镜科'],
        ['康复科', '康复医学科住院']
    ]
    for pair in equal_pairs:
        if (row['开单科室'] in pair) & (row['cDeptName_df2'] in pair):
            return True
    return False


def compare_columns2(row):
    if row['执行科室'] == row['cPFDeptName_df2']:
        return True
    equal_pairs = [
        ['消化内科', '消化内镜科'],
        ['康复科', '康复医学科住院']
    ]
    for pair in equal_pairs:
        if (row['执行科室'] in pair) & (row['cPFDeptName_df2'] in pair):
            return True
    return False


merged_df['开单科室是否一致'] = merged_df.apply(compare_columns1, axis=1)
merged_df['执行科室是否一致'] = merged_df.apply(compare_columns2, axis=1)
merged_df['金额是否一致'] = merged_df['je'] == merged_df['金额']

merged_df = merged_df[(merged_df['开单科室是否一致'] == False) | (merged_df['执行科室是否一致'] == False) | (
        merged_df['金额是否一致'] == False)]

# 输出到新的Excel文件
merged_df.to_excel(f'./runtime/diff/{name}{optype}_差异结果.xlsx', index=False)
