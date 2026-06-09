import os
import pandas as pd
import re


# ================= 核心标准化函数 =================
def batch_normalize_grf(data_path, weight_info_path, output_path, gravity=9.81):
    """
    对GRF力台数据进行体重标准化

    参数:
        data_path: GRF数据文件路径 (如 GRF_ground_force_vy.csv)
        weight_info_path: 体重信息文件路径
        output_path: 输出文件路径
        gravity: 重力加速度 (默认9.81, 结果为BW; 设为1则为N/kg)
    """
    try:
        weight_df = pd.read_csv(weight_info_path)
        weight_df['people'] = weight_df['people'].astype(str).str.strip()
        weight_lookup = weight_df.set_index('people')['weight'].to_dict()

        data_df = pd.read_csv(data_path)
        normalized_df = data_df.copy()

        success_count = 0
        for col in data_df.columns:
            # 匹配受试者ID (例如 S1T1V21 -> S1, S10T2V11 -> S10)
            match = re.match(r'([sS]\d+)', col)
            if match:
                subject_id = match.group(1).upper()
                if subject_id in weight_lookup:
                    weight = weight_lookup[subject_id]
                    # 核心公式: 原始值(N) / (体重kg * 9.81) = BW
                    normalized_df[col] = data_df[col] / (weight * gravity)
                    success_count += 1

        if success_count > 0:
            normalized_df.to_csv(output_path, index=False)
            print(f"  ✅ 成功标准化 ({success_count} 列)")
        else:
            print(f"  ⚠️ 未找到匹配的受试者ID，跳过保存")

    except Exception as e:
        print(f"  ❌ 处理出错: {e}")


# ================= 配置区 =================
# 输入目录 (GRF汇总数据所在位置)
input_root = r"G:\Carbon_Plate_Shoes_Data\STO_ForDeepLearning\Data_CSV_Split\High_Speed\Interpolte_data\Force_plate\Interpolte_huizhong_data_forceplate"

# 输出目录 (标准化后的数据保存位置)
output_root = r"G:\Carbon_Plate_Shoes_Data\STO_ForDeepLearning\Data_CSV_Split\High_Speed\Interpolte_data\Force_plate\interpolte_huizhong_noemalization"

# 体重信息文件
weight_file = r"G:\Carbon_Plate_Shoes_Data\STO_ForDeepLearning\baseline_01.csv"

# 需要标准化的GRF力台数据文件名
target_filenames = [
    # 地面反力 (Ground Reaction Force) - 三个方向
    # "GRF_ground_force_vx.csv",   # 前后方向 (AP)
    # "GRF_ground_force_vy.csv",   # 垂直方向 (Vertical)
    # "GRF_ground_force_vz.csv",   # 左右方向 (ML)

    # 如果有第二块力台的数据，也加上
    "GRF_1_ground_force_vx.csv",
    "GRF_1_ground_force_vy.csv",
    "GRF_1_ground_force_vz.csv",
]
# ==========================================

print(f"🚀 开始任务：准备批量标准化 {len(target_filenames)} 个GRF文件...")

total_processed = 0

# 遍历目标文件夹
for root, dirs, files in os.walk(input_root):
    for file in files:
        if file in target_filenames:
            # 1. 确定路径
            original_file_path = os.path.join(root, file)
            rel_path = os.path.relpath(root, input_root)
            target_dir = os.path.join(output_root, rel_path)

            if not os.path.exists(target_dir):
                os.makedirs(target_dir)

            save_file_path = os.path.join(target_dir, file)

            # 2. GRF力数据统一用 gravity=9.81 标准化为BW
            current_gravity = 9.81
            unit_info = "BW (除以 Weight*9.81)"

            # 3. 调用标准化函数
            print(f"[正在处理] {file:<40} | 模式: {unit_info}")

            batch_normalize_grf(
                data_path=original_file_path,
                weight_info_path=weight_file,
                output_path=save_file_path,
                gravity=current_gravity
            )
            total_processed += 1

print("\n" + "=" * 50)
print(f"🎉 任务完成！共处理了 {total_processed} 个文件。")
print(f"💾 结果已保存在: {output_root}")
print("=" * 50)
