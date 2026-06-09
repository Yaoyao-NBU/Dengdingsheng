# -*- coding: utf-8 -*-
"""
批量提取各个关节的IK和ID数据
按器具分组汇总所有受试者的数据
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

# 3. 目标关节列表
# IK关节（角度）
IK_JOINTS = [
    'pelvis_tilt', 'pelvis_list', 'pelvis_rotation',
    'pelvis_tx', 'pelvis_ty', 'pelvis_tz',
    'hip_flexion', 'hip_adduction', 'hip_rotation',
    'knee_angle', 'ankle_angle', 'subtalar_angle'
]

# ID关节（力矩/力）
ID_JOINTS = [
    'pelvis_tilt', 'pelvis_list', 'pelvis_rotation',
    'pelvis_tx', 'pelvis_ty', 'pelvis_tz',
    'hip_flexion', 'hip_adduction', 'hip_rotation',
    'knee_angle', 'ankle_angle', 'subtalar_angle'
]

# ID后缀映射
ID_SUFFIX_MAPPING = {
    'pelvis_tilt': '_moment',
    'pelvis_list': '_moment',
    'pelvis_rotation': '_moment',
    'pelvis_tx': '_force',
    'pelvis_ty': '_force',
    'pelvis_tz': '_force',
    'hip_flexion': '_moment',
    'hip_adduction': '_moment',
    'hip_rotation': '_moment',
    'knee_angle': '_moment',
    'ankle_angle': '_moment',
    'subtalar_angle': '_moment'
}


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


def get_joint_columns(df_columns, joint_name, data_type='ik'):
    """
    获取指定关节的所有列名（左右两侧）

    参数:
        df_columns: DataFrame的列名列表
        joint_name: 关节名称，如 'knee_angle'
        data_type: 数据类型，'ik' 或 'id'

    返回:
        list: 匹配的列名列表
    """
    matched_columns = []

    # pelvis相关列名没有_r或_l后缀
    pelvis_joints = ['pelvis_tilt', 'pelvis_list', 'pelvis_rotation', 'pelvis_tx', 'pelvis_ty', 'pelvis_tz']

    for col in df_columns:
        if joint_name in pelvis_joints:
            if data_type == 'ik':
                # IK pelvis列名格式：joint_name（无后缀）
                if col == joint_name:
                    matched_columns.append(col)
            elif data_type == 'id':
                # ID pelvis列名格式：joint_name_moment 或 joint_name_force
                if col == f'{joint_name}_moment' or col == f'{joint_name}_force':
                    matched_columns.append(col)
        elif data_type == 'ik':
            # IK列名格式：joint_name_r 或 joint_name_l
            if col.startswith(joint_name) and (col.endswith('_r') or col.endswith('_l')):
                matched_columns.append(col)
        elif data_type == 'id':
            # ID列名格式：joint_name_r_moment, joint_name_l_moment, joint_name_r_force, joint_name_l_force
            if col.startswith(joint_name) and (col.endswith('_moment') or col.endswith('_force')):
                matched_columns.append(col)

    return matched_columns


def summarize_data(base_input_dir, target_joints, data_type='ik'):
    """
    按器具类型汇总所有受试者的关节数据

    参数:
        base_input_dir: 输入目录
        target_joints: 目标关节列表
        data_type: 数据类型，'ik' 或 'id'

    返回:
        dict: {brace_code: {joint_name: {col: DataFrame}}}
    """
    # 初始化存储结构
    brace_data = {}
    for brace_code in BRACE_MAPPING.keys():
        brace_data[brace_code] = {}
        for joint in target_joints:
            brace_data[brace_code][joint] = []

    total_files = 0

    # 检查输入目录
    if not os.path.exists(base_input_dir):
        print(f"[ERROR] Path not found: {base_input_dir}")
        return {}

    # 遍历所有受试者文件夹
    for subject in sorted(os.listdir(base_input_dir)):
        subject_path = os.path.join(base_input_dir, subject)

        if not os.path.isdir(subject_path):
            continue

        # 进入ik或id文件夹
        data_path = os.path.join(subject_path, data_type)
        if not os.path.exists(data_path):
            print(f"[WARN] Subject {subject} missing {data_type} folder")
            continue

        # 遍历文件夹中的所有文件
        for filename in sorted(os.listdir(data_path)):
            # 检查文件类型
            if not filename.endswith(f'_{data_type}.csv'):
                continue

            # 提取器具类型
            brace_code = get_brace_type(filename)
            if brace_code is None or brace_code not in BRACE_MAPPING:
                print(f"[WARN] Cannot identify brace type: {filename}")
                continue

            # 读取CSV文件
            file_path = os.path.join(data_path, filename)
            try:
                df = pd.read_csv(file_path)
            except Exception as e:
                print(f"[ERROR] Failed to read {file_path}: {e}")
                continue

            # 提取每个关节的数据
            for joint in target_joints:
                joint_columns = get_joint_columns(df.columns, joint, data_type)

                if joint_columns:
                    # 使用文件名作为列名
                    col_name = filename.replace(f'_{data_type}.csv', '')

                    # 对于每个关节列，单独存储
                    for col in joint_columns:
                        # 生成唯一的列名：文件名_列名
                        unique_col_name = f"{col_name}_{col}"
                        brace_data[brace_code][joint].append(
                            df[col].reset_index(drop=True).rename(unique_col_name)
                        )

            total_files += 1

    # 合并数据
    result = {}
    for brace_code in BRACE_MAPPING.keys():
        result[brace_code] = {}
        for joint in target_joints:
            if brace_data[brace_code][joint]:
                result[brace_code][joint] = pd.concat(
                    brace_data[brace_code][joint], axis=1
                )
            else:
                result[brace_code][joint] = pd.DataFrame()

    print(f'[OK] Summarized {total_files} {data_type} files')
    return result


def save_results(result, output_dir, data_type):
    """
    保存结果到对应的器具文件夹
    """
    if not result:
        print("[WARN] No results to save")
        return

    for brace_code, brace_name in BRACE_MAPPING.items():
        if brace_code not in result:
            continue

        # 创建器具文件夹
        brace_output_dir = os.path.join(output_dir, brace_name)
        os.makedirs(brace_output_dir, exist_ok=True)

        for joint, df in result[brace_code].items():
            if df.empty:
                print(f"[WARN] [{brace_name}] Joint {joint} has no data")
                continue

            # 保存文件
            save_path = os.path.join(brace_output_dir, f'{data_type}_{joint}.csv')
            df.to_csv(save_path, index=False)
            print(f"[SAVED] {brace_name}/{data_type}_{joint}.csv")

    print(f'[OK] All {data_type} data saved to: {output_dir}')


def main():
    """主函数"""
    print("=" * 60)
    print("  Batch Processing All Joints IK/ID Data...")
    print("=" * 60)

    print(f"\n  Input:  {BASE_INPUT_DIR}")
    print(f"  Output: {BASE_OUTPUT_DIR}")
    print(f"\n  IK Joints: {IK_JOINTS}")
    print(f"  ID Joints: {ID_JOINTS}")
    print(f"\n  Brace Types:")
    for k, v in BRACE_MAPPING.items():
        print(f"    {k} -> {v}")

    # 处理IK数据
    print("\n" + "=" * 60)
    print("  Processing IK Data...")
    print("=" * 60)
    ik_result = summarize_data(BASE_INPUT_DIR, IK_JOINTS, 'ik')
    save_results(ik_result, BASE_OUTPUT_DIR, 'ik')

    # 处理ID数据
    print("\n" + "=" * 60)
    print("  Processing ID Data...")
    print("=" * 60)
    id_result = summarize_data(BASE_INPUT_DIR, ID_JOINTS, 'id')
    save_results(id_result, BASE_OUTPUT_DIR, 'id')

    print("\n" + "=" * 60)
    print("  All Joints IK/ID Data Processing Complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
