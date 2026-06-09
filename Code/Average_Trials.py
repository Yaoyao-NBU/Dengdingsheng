# -*- coding: utf-8 -*-
"""
对同一受试者的多个Trials进行平均
例如：CYT_zs02, CYT_zs03, CYT_zs04 -> CYT_zs（平均值）
"""
import os
import pandas as pd
import re


def get_subject_brace_key(column_name):
    """
    从列名中提取 受试者_器具 作为分组key
    例如：CYT_zs02 -> CYT_zs
          CYT_zs02_hip_flexion_r -> CYT_zs
          FBS_zst01 -> FBS_zst
          DDS_zsg03 -> DDS_zsg
    """
    # 匹配：受试者_器具编号_可选关节后缀
    match = re.match(r'^([A-Z]+)_([a-z]+)\d+(_.*)?$', column_name)
    if match:
        subject = match.group(1)  # 受试者名字，如 CYT
        brace = match.group(2)    # 器具类型，如 zs
        return f"{subject}_{brace}"
    return None


def process_csv(file_path, output_path):
    """处理单个CSV：对同一受试者的多个Trials取平均"""
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            return

        # 按 受试者_器具 分组
        groups = {}
        for col in df.columns:
            key = get_subject_brace_key(col)
            if key:
                if key not in groups:
                    groups[key] = []
                groups[key].append(col)

        # 对每组求平均
        df_averaged = pd.DataFrame()

        # 如果有time列，保留它
        if 'time' in df.columns:
            df_averaged['time'] = df['time']

        for key, columns in groups.items():
            numeric_cols = df[columns].select_dtypes(include=['number']).columns
            if not numeric_cols.empty:
                df_averaged[key] = df[numeric_cols].mean(axis=1)

        if not df_averaged.empty:
            df_averaged.to_csv(output_path, index=False)
            print(f"[OK] {os.path.basename(output_path)} ({len(groups)} subjects)")
        else:
            print(f"[WARN] No valid groups found in {file_path}")

    except Exception as e:
        print(f"[ERROR] {file_path}: {e}")


def batch_process(input_root, output_root):
    """遍历所有子文件夹进行处理"""
    print(f"Scanning: {input_root}")
    print("=" * 60)

    for root, dirs, files in os.walk(input_root):
        for file in files:
            if file.endswith('.csv'):
                input_file_path = os.path.join(root, file)

                # 保持子文件夹结构
                relative_path = os.path.relpath(root, input_root)
                target_dir = os.path.join(output_root, relative_path)

                if not os.path.exists(target_dir):
                    os.makedirs(target_dir)

                output_file_path = os.path.join(target_dir, file)
                process_csv(input_file_path, output_file_path)

    print("=" * 60)
    print("[OK] All done!")


# ===================== 配置区域 =====================
input_path = r'G:\Dengdingsheng\CSV\spm_value\interpolat_data'
output_path = r'G:\Dengdingsheng\CSV\spm_value\output_data_average'

if __name__ == '__main__':
    print("=" * 60)
    print("  Averaging Trials by Subject...")
    print("=" * 60)
    print(f"\n  Input:  {input_path}")
    print(f"  Output: {output_path}")
    print()

    batch_process(input_path, output_path)
