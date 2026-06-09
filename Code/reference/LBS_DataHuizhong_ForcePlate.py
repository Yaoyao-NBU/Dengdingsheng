import os
import pandas as pd
import fnmatch

# ===================== 配置区域 (修改这里) =====================
# 1. 基础路径
BASE_INPUT_DIR = r'G:\Carbon_Plate_Shoes_Data\STO_ForDeepLearning\Data_CSV_Split\High_Speed\Interpolte_data\Interpolte_data'
BASE_OUTPUT_DIR = r'G:\Carbon_Plate_Shoes_Data\STO_ForDeepLearning\Data_CSV_Split\High_Speed\Interpolte_data\Force_plate\Interpolte_huizhong_data_forceplate'

# 2. 批量处理列表
RUNNER_TYPES = ['Amateur_Runner', 'Elite_Runner']  # 受试者人群
STIFFNESS_LIST = ['T1', 'T2', 'T3']  # 刚度条件

# 3. 文件匹配模式
# 力台文件命名格式: S1T1V21.csv, S1T1V22.csv 等
# 匹配模式说明: * 表示任意前缀, *_GRF.csv 也可以改成你需要的模式
TARGET_FILE_PATTERN = '*.csv'

# 4. 需要提取的力台数据列名
# 根据你的力台文件实际列名修改，以下是常见的力台数据列：
TARGET_COLUMNS = [
    # 地面反作用力 (Ground Reaction Force)
    '1_ground_force_vx',      # 地面反力 X方向 (前后)
    '1_ground_force_vy',      # 地面反力 Y方向 (上下)
    '1_ground_force_vz',      # 地面反力 Z方向 (左右)
    # 地面反力作用点位置 (Center of Pressure)
    '1_ground_force_px',      # COP X坐标
    '1_ground_force_py',      # COP Y坐标
    '1_ground_force_pz',      # COP Z坐标
    # 地面力矩 (Ground Torque)
    '1_ground_torque_x',      # 地面力矩 X方向
    '1_ground_torque_y',      # 地面力矩 Y方向
    '1_ground_torque_z',      # 地面力矩 Z方向
]


# ===================== 核心汇总函数 =====================
def summarize_force_plate(root_dir, target_stiffness, target_file_pattern, target_columns):
    """
    从力台CSV文件中提取指定列并汇总

    参数:
        root_dir: 基础输入目录 (如 .../Interpolte_data/Amateur_Runner)
        target_stiffness: 目标刚度条件 (如 'T1')
        target_file_pattern: 文件匹配模式 (如 '*.csv')
        target_columns: 需要提取的列名列表
    """
    temp_storage = {col: [] for col in target_columns}
    total_files = 0

    if not os.path.exists(root_dir):
        print(f"❌ 路径不存在，跳过: {root_dir}")
        return {}

    # 遍历受试者文件夹 (S1, S2, ...)
    for subject in sorted(os.listdir(root_dir)):
        subject_path = os.path.join(root_dir, subject)
        if not os.path.isdir(subject_path):
            continue

        # 进入刚度条件文件夹 (T1, T2, T3)
        stiffness_path = os.path.join(subject_path, target_stiffness)
        if not os.path.exists(stiffness_path):
            continue

        # 力台CSV文件直接在刚度文件夹下 (如 S1T1V21.csv)
        # 需要排除子文件夹 (如 S1T1V21/)
        for file in sorted(os.listdir(stiffness_path)):
            file_path = os.path.join(stiffness_path, file)

            # 跳过子文件夹，只处理CSV文件
            if os.path.isdir(file_path):
                continue

            # 匹配文件名模式
            if not fnmatch.fnmatch(file, target_file_pattern):
                continue

            try:
                df = pd.read_csv(file_path)

                # 用文件名(不含扩展名)作为列名标识，如 S1T1V21
                col_name = os.path.splitext(file)[0]

                for col in target_columns:
                    if col in df.columns:
                        temp_storage[col].append(df[col].reset_index(drop=True).rename(col_name))

                total_files += 1

            except Exception as e:
                print(f"⚠️ 读取文件失败: {file_path}, 错误: {e}")

    # 一次性合并
    result = {}
    for col, col_list in temp_storage.items():
        if col_list:
            result[col] = pd.concat(col_list, axis=1)
            result[col] = result[col].copy()
        else:
            result[col] = pd.DataFrame()

    print(f'✅ 本组汇总完成，共处理 {total_files} 个文件')
    return result


# ===================== 保存为 CSV =====================
def save_results(result, output_dir, stiffness):
    if not result:
        print("⚠️ 结果为空，跳过保存")
        return

    os.makedirs(output_dir, exist_ok=True)

    for col, df in result.items():
        if df.empty:
            continue
        save_path = os.path.join(output_dir, f'GRF_{col}.csv')
        df.to_csv(save_path, index=False)

    print(f'💾 数据已保存至: {output_dir}')


# ===================== 主程序 =====================
if __name__ == '__main__':
    print("🚀 开始批量提取力台数据...\n")

    for runner_type in RUNNER_TYPES:
        for stiffness in STIFFNESS_LIST:
            # 1. 动态构建输入路径
            current_input_dir = os.path.join(BASE_INPUT_DIR, runner_type)

            # 2. 动态构建输出路径 (保存到 GRF 子文件夹)
            current_output_dir = os.path.join(BASE_OUTPUT_DIR, runner_type, stiffness, 'GRF')

            print(f"--------------------------------------------------")
            print(f"正在处理: [{runner_type}] - [{stiffness}]")
            print(f"📂 输入源: {current_input_dir}")
            print(f"📂 输出地: {current_output_dir}")

            # 3. 调用核心函数
            result_data = summarize_force_plate(current_input_dir, stiffness, TARGET_FILE_PATTERN, TARGET_COLUMNS)

            # 4. 保存结果
            save_results(result_data, current_output_dir, stiffness)

    print("\n🎉 所有力台数据提取任务完成！")
