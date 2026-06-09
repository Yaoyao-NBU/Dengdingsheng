# -*- coding: utf-8 -*-
"""
单因素重复测量方差分析 + 柱状图
适用于：同一受试者在不同器具条件下的测量数据
输出结果按 Max、Min、Range 分类保存
"""
import os
import pandas as pd
import pingouin as pg
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np

# ==========================================
# 0. 字体设置
# ==========================================
# 使用支持中文的字体
mpl.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'STSong', 'Arial']
mpl.rcParams['font.family'] = 'sans-serif'
mpl.rcParams['axes.unicode_minus'] = False


# ==========================================
# 1. 配置区域
# ==========================================
INPUT_DIR = r'G:\Dengdingsheng\CSV\cha_value\output_data_features'
OUTPUT_DIR = r'G:\Dengdingsheng\CSV\cha_value\statistical_results'

# 器具条件（列名）
CONDITIONS = ['zs', 'zst', 'zsg', 'zsb']

# 器具标签（用于图表显示 - 中文）
CONDITION_LABELS = {
    'zs': '无护具正手',
    'zst': '弹性护膝',
    'zsg': '刚性护膝',
    'zsb': '髌骨带'
}

# 颜色方案
COLORS = {
    'zs': '#FF6B6B',     # 红色
    'zst': '#4ECDC4',    # 青色
    'zsg': '#45B7D1',    # 蓝色
    'zsb': '#96CEB4'     # 绿色
}

# 要处理的特征类型
FEATURE_TYPES = ['Max', 'Min', 'Range']

# Y轴标签映射（根据关节和特征类型生成）
def get_y_label(joint_name, feature_type):
    """生成Y轴标签"""
    # 关节名称映射
    joint_labels = {
        'ik_pelvis_tilt': 'Pelvis Tilt',
        'ik_pelvis_list': 'Pelvis List',
        'ik_pelvis_rotation': 'Pelvis Rotation',
        'ik_pelvis_tx': 'Pelvis Tx',
        'ik_pelvis_ty': 'Pelvis Ty',
        'ik_pelvis_tz': 'Pelvis Tz',
        'ik_hip_flexion': 'Hip Flexion',
        'ik_hip_adduction': 'Hip Adduction',
        'ik_hip_rotation': 'Hip Rotation',
        'ik_knee_angle': 'Knee Angle',
        'ik_ankle_angle': 'Ankle Angle',
        'ik_subtalar_angle': 'Subtalar Angle',
        'id_pelvis_tilt': 'Pelvis Tilt Moment',
        'id_pelvis_list': 'Pelvis List Moment',
        'id_pelvis_rotation': 'Pelvis Rotation Moment',
        'id_pelvis_tx': 'Pelvis Tx Force',
        'id_pelvis_ty': 'Pelvis Ty Force',
        'id_pelvis_tz': 'Pelvis Tz Force',
        'id_hip_flexion': 'Hip Flexion Moment',
        'id_hip_adduction': 'Hip Adduction Moment',
        'id_hip_rotation': 'Hip Rotation Moment',
        'id_knee_angle': 'Knee Angle Moment',
        'id_ankle_angle': 'Ankle Angle Moment',
        'id_subtalar_angle': 'Subtalar Angle Moment'
    }

    # 特征类型标签
    feature_labels = {
        'Max': 'Peak',
        'Min': 'Minimum',
        'Range': 'ROM'
    }

    joint_label = joint_labels.get(joint_name, joint_name)
    feature_label = feature_labels.get(feature_type, feature_type)

    # 判断单位
    if 'id_' in joint_name:
        if 'force' in joint_name.lower() or 'tx' in joint_name or 'ty' in joint_name or 'tz' in joint_name:
            unit = 'N'
        else:
            unit = 'Nmm'
    else:
        unit = '°'

    return f'{feature_label} {joint_label} ({unit})'


# ==========================================
# 2. 统计分析函数
# ==========================================
def run_one_way_anova(file_path):
    """
    运行单因素重复测量方差分析

    参数:
        file_path: CSV文件路径

    返回:
        df_long: 长格式数据
        aov: 方差分析结果
        posthoc: 事后检验结果
        desc_stats: 描述性统计
    """
    # 读取数据
    df = pd.read_csv(file_path, index_col=0)

    # 转换为长格式
    df_long = df.reset_index().melt(id_vars=['Subject'], var_name='Condition', value_name='Value')
    df_long = df_long.dropna(subset=['Value'])

    # 描述性统计
    desc_stats = df_long.groupby('Condition')['Value'].agg(['mean', 'std', 'count']).reset_index()
    desc_stats.columns = ['Condition', 'Mean', 'SD', 'N']

    # 单因素重复测量方差分析
    aov = pg.rm_anova(dv='Value', within='Condition', subject='Subject',
                      data=df_long, correction=True)

    # 事后检验（Bonferroni校正）
    posthoc = pg.pairwise_tests(dv='Value', within='Condition', subject='Subject',
                                data=df_long, padjust='bonf')

    return df_long, aov, posthoc, desc_stats


# ==========================================
# 3. 绘图函数
# ==========================================
def generate_bar_plot(desc_stats, posthoc, feature_name, save_dir, y_label):
    """
    生成带显著性标记的柱状图
    """
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)

    # 准备数据
    conditions = desc_stats['Condition'].tolist()
    means = desc_stats['Mean'].tolist()
    sds = desc_stats['SD'].tolist()

    x = np.arange(len(conditions))
    width = 0.6

    # 画柱子
    bars = ax.bar(x, means, width, yerr=sds, capsize=8,
                  color=[COLORS[c] for c in conditions],
                  edgecolor='black', linewidth=1.5,
                  error_kw=dict(lw=1.5, capthick=1.5))

    # 添加数据标签
    for bar, mean in zip(bars, means):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2., height,
                f'{mean:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # --- 标注显著性 ---
    y_max = max([m + s for m, s in zip(means, sds)])
    y_min = min([m - s for m, s in zip(means, sds)])
    y_range = y_max - y_min if y_max != y_min else 1.0

    # 如果有负数，画0基准线
    if y_min < 0:
        ax.axhline(0, color='black', linewidth=1.2)

    current_y_offset = y_max + y_range * 0.05
    step_y = y_range * 0.08

    def get_stars(p_val):
        if pd.isna(p_val) or p_val >= 0.05:
            return None
        if p_val < 0.001:
            return '***'
        if p_val < 0.01:
            return '**'
        return '*'

    # 标注显著性（使用未校正p值 p-unc）
    if not posthoc.empty:
        for _, row in posthoc.iterrows():
            # 使用未校正p值来判断显著性
            p_val = row.get('p-unc', 1)

            # 如果未校正p值显著，才标记
            if pd.isna(p_val) or p_val >= 0.05:
                continue

            stars = get_stars(p_val)
            if stars is None:
                continue

            cond_A, cond_B = row['A'], row['B']
            if cond_A not in conditions or cond_B not in conditions:
                continue

            idx_A = conditions.index(cond_A)
            idx_B = conditions.index(cond_B)

            x1, x2 = x[idx_A], x[idx_B]
            h = y_range * 0.02

            ax.plot([x1, x1, x2, x2], [current_y_offset, current_y_offset + h,
                                        current_y_offset + h, current_y_offset],
                    lw=1.5, color='black')
            ax.text((x1 + x2) / 2, current_y_offset + h + y_range * 0.01, stars,
                    ha='center', va='bottom', color='black',
                    fontsize=14, fontweight='bold')

            current_y_offset += step_y

    # 动态调整Y轴
    top_padding = y_range * 0.15
    if y_min < 0:
        ax.set_ylim(y_min - y_range * 0.1, current_y_offset + top_padding)
    else:
        ax.set_ylim(0, current_y_offset + top_padding)

    # 设置X轴标签
    x_labels = [CONDITION_LABELS.get(c, c) for c in conditions]
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels, fontsize=14, fontweight='bold')

    # 设置轴标签
    ax.set_ylabel(y_label, fontsize=16, fontweight='bold', labelpad=10)
    ax.set_xlabel('Brace Condition', fontsize=16, fontweight='bold', labelpad=10)

    # 设置刻度
    ax.tick_params(axis='y', labelsize=14)

    # 美化边框
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_linewidth(1.5)
    ax.spines['left'].set_linewidth(1.5)

    plt.tight_layout()

    # 保存图片
    plt.savefig(os.path.join(save_dir, f"{feature_name}_BarChart.png"), bbox_inches='tight')
    plt.savefig(os.path.join(save_dir, f"{feature_name}_BarChart.pdf"), bbox_inches='tight')
    plt.close()


# ==========================================
# 4. 主处理函数
# ==========================================
def process_single_file(file_path, save_dir, y_label):
    """
    处理单个文件：统计分析 + 绘图
    """
    filename = os.path.basename(file_path)
    feature_name = os.path.splitext(filename)[0]
    print(f"  Processing: {filename}")

    try:
        # 运行统计分析
        df_long, aov, posthoc, desc_stats = run_one_way_anova(file_path)

        # 获取p值
        p_val = aov['p-unc'].values[0] if 'p-unc' in aov.columns else 1.0
        p_corr = aov['p-GG-corr'].values[0] if 'p-GG-corr' in aov.columns else p_val

        if pd.isna(p_corr):
            p_corr = p_val

        # 判断显著性
        if p_corr < 0.001:
            status = "p < 0.001 (***显著)"
        elif p_corr < 0.01:
            status = "p < 0.01 (**显著)"
        elif p_corr < 0.05:
            status = "p < 0.05 (*显著)"
        else:
            status = "p >= 0.05 (不显著)"

        print(f"    ANOVA: {status}")

        # 保存统计结果
        output_path = os.path.join(save_dir, f"{feature_name}_Stats.csv")

        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            f.write(f"=== {feature_name} ===\n\n")

            f.write("=== 1. Descriptive Statistics (描述性统计) ===\n")
            desc_stats.to_csv(f, index=False)
            f.write("\n\n")

            f.write("=== 2. ANOVA Results (方差分析结果) ===\n")
            aov.to_csv(f, index=False)
            f.write("\n\n")

            f.write("=== 3. Post-Hoc Results (事后检验: Bonferroni) ===\n")
            posthoc.to_csv(f, index=False)
            f.write("\n")

        # 生成柱状图
        generate_bar_plot(desc_stats, posthoc, feature_name, save_dir, y_label)
        print(f"    Chart saved: {feature_name}_BarChart.png/pdf")

        return True

    except Exception as e:
        print(f"    [ERROR] {filename}: {e}")
        return False


# ==========================================
# 5. 主程序入口
# ==========================================
def main():
    print("=" * 60)
    print("  One-Way Repeated Measures ANOVA + Bar Plot")
    print("=" * 60)
    print(f"\n  Input:  {INPUT_DIR}")
    print(f"  Output: {OUTPUT_DIR}")
    print(f"\n  Conditions: {CONDITIONS}")
    print(f"  Feature Types: {FEATURE_TYPES}")

    # 创建输出目录结构
    for feature_type in FEATURE_TYPES:
        os.makedirs(os.path.join(OUTPUT_DIR, feature_type), exist_ok=True)

    # 处理每种特征类型
    total_processed = 0

    for feature_type in FEATURE_TYPES:
        print(f"\n{'=' * 60}")
        print(f"  Processing {feature_type} files...")
        print(f"{'=' * 60}")

        # 获取该特征类型的所有文件
        feature_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(f'_{feature_type}.csv')]

        if not feature_files:
            print(f"  No {feature_type} files found!")
            continue

        save_dir = os.path.join(OUTPUT_DIR, feature_type)

        for filename in feature_files:
            file_path = os.path.join(INPUT_DIR, filename)

            # 从文件名提取关节名称，生成Y轴标签
            joint_name = filename.replace(f'_{feature_type}.csv', '')
            y_label = get_y_label(joint_name, feature_type)

            success = process_single_file(file_path, save_dir, y_label)
            if success:
                total_processed += 1

    print("\n" + "=" * 60)
    print(f"  Done! Total processed: {total_processed} files")
    print("=" * 60)
    print(f"\n  Results saved to: {OUTPUT_DIR}")
    print("  - Max/: 最大值统计结果")
    print("  - Min/: 最小值统计结果")
    print("  - Range/: 活动范围统计结果")


if __name__ == '__main__':
    main()
