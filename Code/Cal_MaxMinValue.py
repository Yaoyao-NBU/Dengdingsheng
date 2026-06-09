# -*- coding: utf-8 -*-
"""
计算关节角度的最大值和最小值
输出格式：按器具为列，每行是一个受试者（适合单因素方差分析）
"""
import os
import pandas as pd
import re


# ===================== 配置区域 =====================
INPUT_DIR = r'G:\Dengdingsheng\CSV\output_data'
OUTPUT_DIR = r'G:\Dengdingsheng\CSV\output_data_features'

# 要处理的器具类型
BRACE_TYPES = ['zs', 'zst', 'zsg', 'zsb']

# 要处理的文件名（关节）
TARGET_FILES = [
    'ik_pelvis_tilt.csv', 'ik_pelvis_list.csv', 'ik_pelvis_rotation.csv',
    'ik_pelvis_tx.csv', 'ik_pelvis_ty.csv', 'ik_pelvis_tz.csv',
    'ik_hip_flexion.csv', 'ik_hip_adduction.csv', 'ik_hip_rotation.csv',
    'ik_knee_angle.csv', 'ik_ankle_angle.csv', 'ik_subtalar_angle.csv',
    'id_pelvis_tilt.csv', 'id_pelvis_list.csv', 'id_pelvis_rotation.csv',
    'id_pelvis_tx.csv', 'id_pelvis_ty.csv', 'id_pelvis_tz.csv',
    'id_hip_flexion.csv', 'id_hip_adduction.csv', 'id_hip_rotation.csv',
    'id_knee_angle.csv', 'id_ankle_angle.csv', 'id_subtalar_angle.csv'
]


def get_subject_id(col_name):
    """
    从列名中提取受试者ID
    例如：CYT_zs02_pelvis_tilt -> CYT
          DDS_zst01_hip_flexion_r -> DDS
    """
    match = re.match(r'^([A-Z]+)_', col_name)
    return match.group(1) if match else col_name


def process_file_for_brace(file_path):
    """
    处理单个文件，计算每列的最大值/最小值，返回按受试者汇总的Series

    参数:
        file_path: CSV文件路径

    返回:
        max_series: 受试者ID为索引，最大值为值的Series
        min_series: 受试者ID为索引，最小值为值的Series
    """
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            return None, None

        # 将非数值转换为NaN（处理 -nan(ind) 等异常值）
        df = df.apply(pd.to_numeric, errors='coerce')

        # 计算每列的最大值和最小值
        max_values = df.max()
        min_values = df.min()

        # 提取受试者ID
        subjects = [get_subject_id(col) for col in df.columns]

        # 创建DataFrame
        max_df = pd.DataFrame({'Subject': subjects, 'Max': max_values.values})
        min_df = pd.DataFrame({'Subject': subjects, 'Min': min_values.values})

        # 按受试者分组取平均（同一受试者可能有多个trial）
        max_series = max_df.groupby('Subject')['Max'].mean()
        min_series = min_df.groupby('Subject')['Min'].mean()

        return max_series, min_series

    except Exception as e:
        print(f"[ERROR] {file_path}: {e}")
        return None, None


def process_joint_across_braces(input_dir, output_dir, filename):
    """
    处理一个关节在所有器具下的数据，输出按器具为列的汇总表

    参数:
        input_dir: 输入目录
        output_dir: 输出目录
        filename: 文件名（如 ik_knee_angle.csv）
    """
    # 收集所有器具的数据
    all_max_data = {}
    all_min_data = {}

    for brace_type in BRACE_TYPES:
        file_path = os.path.join(input_dir, brace_type, filename)

        if os.path.exists(file_path):
            max_series, min_series = process_file_for_brace(file_path)

            if max_series is not None:
                all_max_data[brace_type] = max_series
                all_min_data[brace_type] = min_series
        else:
            print(f"[WARN] File not found: {file_path}")

    if not all_max_data:
        print(f"[WARN] No data found for {filename}")
        return

    # 合并所有器具的数据
    max_df = pd.DataFrame(all_max_data)
    min_df = pd.DataFrame(all_min_data)

    # 按受试者ID排序
    max_df = max_df.sort_index()
    min_df = min_df.sort_index()

    # 保存结果
    base_name = filename.replace('.csv', '')

    max_output_path = os.path.join(output_dir, f'{base_name}_Max.csv')
    min_output_path = os.path.join(output_dir, f'{base_name}_Min.csv')

    max_df.to_csv(max_output_path)
    min_df.to_csv(min_output_path)

    print(f"[OK] {base_name}_Max.csv ({len(max_df)} subjects)")
    print(f"[OK] {base_name}_Min.csv ({len(min_df)} subjects)")


def main():
    """主函数"""
    print("=" * 60)
    print("  Calculating Max/Min Values (ANOVA Format)...")
    print("=" * 60)
    print(f"\n  Input:  {INPUT_DIR}")
    print(f"  Output: {OUTPUT_DIR}")
    print(f"\n  Brace Types: {BRACE_TYPES}")
    print(f"  Target Files: {len(TARGET_FILES)} joints")

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 处理每个关节
    for filename in TARGET_FILES:
        process_joint_across_braces(INPUT_DIR, OUTPUT_DIR, filename)

    print("\n" + "=" * 60)
    print("  Done!")
    print("=" * 60)


if __name__ == '__main__':
    main()
