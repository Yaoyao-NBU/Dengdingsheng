# -*- coding: utf-8 -*-
"""
按器具分组汇总膝关节IK数据
将所有受试者的同一护具的膝关节IK数据汇总到一起
"""
import os
import pandas as pd
import re

# ===================== 配置区域 =====================
# 1. 基础路径
BASE_INPUT_DIR = r'G:\Dengdingsheng\CSV\input_data'
BASE_OUTPUT_DIR = r'G:\Dengdingsheng\CSV\output_data'

# 2. 器具分类映射（文件夹名使用拼音缩写）
BRACE_MAPPING = {
    'zs': 'zs',
    'zst': 'zst',
    'zsg': 'zsg',
    'zsb': 'zsb'
}

# 3. 目标列名（膝关节）
TARGET_COLUMNS = ['knee_angle_r', 'knee_angle_l']


def get_brace_type(filename):
    """
    从文件名中提取器具类型
    例如：CYT_zs02_ik.csv -> zs
          CYT_zst01_ik.csv -> zst
    """
    match = re.search(r'_([a-z]+)\d+_', filename)
    if match:
        brace_code = match.group(1)
        return brace_code
    return None


def summarize_knee_angle_by_brace(base_input_dir, target_columns):
    """
    按器具类型汇总所有受试者的膝关节IK数据

    返回：
        dict: {brace_code: {col_name: DataFrame}}
    """
    brace_data = {}
    for brace_code in BRACE_MAPPING.keys():
        brace_data[brace_code] = {col: [] for col in target_columns}

    total_files = 0

    if not os.path.exists(base_input_dir):
        print(f"[ERROR] 路径不存在: {base_input_dir}")
        return {}

    # 遍历所有受试者文件夹
    for subject in sorted(os.listdir(base_input_dir)):
        subject_path = os.path.join(base_input_dir, subject)

        if not os.path.isdir(subject_path):
            continue

        # 进入ik文件夹
        ik_path = os.path.join(subject_path, 'ik')
        if not os.path.exists(ik_path):
            print(f"[WARN] 受试者 {subject} 缺少ik文件夹，跳过")
            continue

        # 遍历ik文件夹中的所有文件
        for filename in sorted(os.listdir(ik_path)):
            if not filename.endswith('_ik.csv'):
                continue

            # 提取器具类型
            brace_code = get_brace_type(filename)
            if brace_code is None or brace_code not in BRACE_MAPPING:
                print(f"[WARN] 无法识别器具类型: {filename}，跳过")
                continue

            # 读取CSV文件
            file_path = os.path.join(ik_path, filename)
            try:
                df = pd.read_csv(file_path)
            except Exception as e:
                print(f"[ERROR] 读取文件失败: {file_path}, 错误: {e}")
                continue

            # 提取目标列
            for col in target_columns:
                if col in df.columns:
                    # 使用 文件名（去掉_ik.csv后缀）作为列名
                    col_name = filename.replace('_ik.csv', '')
                    brace_data[brace_code][col].append(
                        df[col].reset_index(drop=True).rename(col_name)
                    )
                else:
                    print(f"[WARN] 文件 {filename} 中缺少列 {col}")

            total_files += 1

    # 合并数据
    result = {}
    for brace_code in BRACE_MAPPING.keys():
        result[brace_code] = {}
        for col in target_columns:
            if brace_data[brace_code][col]:
                result[brace_code][col] = pd.concat(
                    brace_data[brace_code][col], axis=1
                )
            else:
                result[brace_code][col] = pd.DataFrame()

    print(f'[OK] 汇总完成，共处理 {total_files} 个文件')
    return result


def save_results(result, output_dir):
    """
    保存结果到对应的器具文件夹
    """
    if not result:
        print("[WARN] 结果为空，跳过保存")
        return

    for brace_code, brace_name in BRACE_MAPPING.items():
        if brace_code not in result:
            continue

        brace_output_dir = os.path.join(output_dir, brace_name)
        os.makedirs(brace_output_dir, exist_ok=True)

        for col, df in result[brace_code].items():
            if df.empty:
                print(f"[WARN] [{brace_name}] 列 {col} 没有数据，跳过保存")
                continue

            save_path = os.path.join(brace_output_dir, f'IK_{col}.csv')
            df.to_csv(save_path, index=False)
            print(f"[SAVED] {brace_name}/{col} -> {save_path}")

    print(f'[OK] 所有数据已保存至: {output_dir}')


if __name__ == '__main__':
    print("=" * 60)
    print("  开始按器具分组汇总膝关节IK数据...")
    print("=" * 60)

    print(f"\n  输入目录: {BASE_INPUT_DIR}")
    print(f"  输出目录: {BASE_OUTPUT_DIR}")
    print(f"\n  目标列: {TARGET_COLUMNS}")
    print(f"  器具分类:")
    for k, v in BRACE_MAPPING.items():
        print(f"    {k} -> {v}")

    # 执行汇总
    result_data = summarize_knee_angle_by_brace(BASE_INPUT_DIR, TARGET_COLUMNS)

    # 保存结果
    save_results(result_data, BASE_OUTPUT_DIR)

    print("\n" + "=" * 60)
    print("  膝关节IK数据汇总完成!")
    print("=" * 60)
