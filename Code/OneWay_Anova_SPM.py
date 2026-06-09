# -*- coding: utf-8 -*-
"""
One-Way Repeated Measures ANOVA — SPM Plot
============================================

功能说明：
-----------
本脚本用于对步态数据进行SPM（Statistical Parametric Mapping，统计参数映射）
单因素重复测量方差分析，并绘制包含以下内容的综合性结果图：
    - 各条件均值曲线（带标准差填充区域）
    - 主效应的显著性区间标注
    - SPM统计检验的p值标注

数据格式要求：
---------------
输入数据为CSV文件，每行代表一个时间点，每列为一个受试者（列名格式：受试者名_条件名）。
数据按4种护具条件分文件夹存放：zs, zst, zsg, zsb。

作者：[Your Name]
日期：2026-06-09
"""

# 导入必要的库
import spm1d
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.font_manager import FontProperties
import os

# ==========================================
# 0. Font Setup — Latin only
# ==========================================
MAIN_FONT = 'Arial'

mpl.rcParams['font.family'] = 'sans-serif'
mpl.rcParams['font.sans-serif'] = [MAIN_FONT, 'Helvetica', 'DejaVu Sans']
mpl.rcParams['mathtext.fontset'] = 'custom'
mpl.rcParams['mathtext.rm'] = MAIN_FONT
mpl.rcParams['mathtext.it'] = MAIN_FONT + ':italic'
mpl.rcParams['mathtext.bf'] = MAIN_FONT + ':bold'
mpl.rcParams['axes.unicode_minus'] = False


# ==========================================
# 1. Configuration
# ==========================================
BASE_DIR = r'G:\Dengdingsheng\CSV\spm_value\output_data_average'
OUTPUT_DIR = r'G:\Dengdingsheng\CSV\spm_value\SPM_Results'

CONDITIONS = ['zs', 'zst', 'zsg', 'zsb']

CONDITION_LABELS = {
    'zs':   'No Brace',
    'zst':  'Elastic Knee Brace',
    'zsg':  'Rigid Knee Brace',
    'zsb':  'Patellar Tendon Strap'
}

COLORS = {
    'zs':   '#FF6B6B',
    'zst':  '#4ECDC4',
    'zsg':  '#45B7D1',
    'zsb':  '#96CEB4'
}

ALPHA = 0.05

# Y-axis labels (English, with units)
Y_LABELS = {
    'IK_knee_angle_l':     'Left Knee Angle (°)',
    'IK_knee_angle_r':     'Right Knee Angle (°)',
    'id_ankle_angle':      'Ankle Moment (N·mm/kg)',
    'id_hip_adduction':    'Hip Adduction Moment (N·mm/kg)',
    'id_hip_flexion':      'Hip Flexion Moment (N·mm/kg)',
    'id_hip_rotation':     'Hip Rotation Moment (N·mm/kg)',
    'id_knee_angle':       'Knee Moment (N·mm/kg)',
    'id_pelvis_list':      'Pelvic List Moment (N·mm/kg)',
    'id_pelvis_rotation':  'Pelvic Rotation Moment (N·mm/kg)',
    'id_pelvis_tilt':      'Pelvic Tilt Moment (N·mm/kg)',
    'id_pelvis_tx':        'Pelvic Anterior-Posterior Force (N/kg)',
    'id_pelvis_ty':        'Pelvic Vertical Force (N/kg)',
    'id_pelvis_tz':        'Pelvic Medial-Lateral Force (N/kg)',
    'id_subtalar_angle':   'Subtalar Moment (N·mm/kg)',
    'ik_ankle_angle':      'Ankle Angle (°)',
    'ik_hip_adduction':    'Hip Adduction Angle (°)',
    'ik_hip_flexion':      'Hip Flexion Angle (°)',
    'ik_hip_rotation':     'Hip Rotation Angle (°)',
    'ik_knee_angle':       'Knee Angle (°)',
    'ik_pelvis_list':      'Pelvic List Angle (°)',
    'ik_pelvis_rotation':  'Pelvic Rotation Angle (°)',
    'ik_pelvis_tilt':      'Pelvic Tilt Angle (°)',
    'ik_pelvis_tx':        'Pelvic Anterior-Posterior Displacement (mm)',
    'ik_pelvis_ty':        'Pelvic Vertical Displacement (mm)',
    'ik_pelvis_tz':        'Pelvic Medial-Lateral Displacement (mm)',
    'ik_subtalar_angle':   'Subtalar Angle (°)',
}

# Reusable font properties
FONT_LABEL  = FontProperties(family=MAIN_FONT, weight='bold', size=24)
FONT_LEGEND = FontProperties(family=MAIN_FONT, weight='bold', size=22)
FONT_PVAL   = FontProperties(family=MAIN_FONT, weight='bold', size=24)
FONT_EFFECT = FontProperties(family=MAIN_FONT, weight='bold', size=24)


# ==========================================
# 2. Data Loading
# ==========================================
def load_data(metric_name):
    """Load data for one metric across all 4 conditions.

    Returns:
        data_list: list of 4 numpy arrays, each shape (n_timepoints, n_subjects)
    """
    data_list = []

    for cond in CONDITIONS:
        file_path = os.path.join(BASE_DIR, cond, f"{metric_name}.csv")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        df = pd.read_csv(file_path)
        subject_cols = [col for col in df.columns if col != 'time']
        data = df[subject_cols].values
        data_list.append(data)

    return data_list


# ==========================================
# 3. SPM One-Way ANOVA + Plot
# ==========================================
def spm_one_way_anova_plot(metric_name, alpha=ALPHA):
    """Run SPM one-way repeated-measures ANOVA and produce the figure."""

    print(f"\n  Processing: {metric_name}")

    # --- Load & balance ---
    data_list = load_data(metric_name)

    min_subjects   = min(d.shape[1] for d in data_list)
    min_timepoints = min(d.shape[0] for d in data_list)

    balanced_groups = [d[:min_timepoints, :min_subjects] for d in data_list]

    # Stack: each row = one subject-in-condition, each col = one timepoint
    Y = np.vstack([d.T for d in balanced_groups])

    n_conditions = len(CONDITIONS)
    n_subjects   = min_subjects

    # --- Factor coding ---
    FACTOR_A = np.repeat(np.arange(n_conditions), n_subjects)

    # --- SPM inference ---
    s  = spm1d.stats.anova1(Y, FACTOR_A, equal_var=True)
    si = s.inference(alpha)

    # --- Plot ---
    fig, ax = plt.subplots(figsize=(12, 9), dpi=600)

    x = np.linspace(0, 100, min_timepoints)

    for i, cond in enumerate(CONDITIONS):
        mean = np.mean(balanced_groups[i], axis=1)
        std  = np.std(balanced_groups[i], axis=1)

        ax.fill_between(x, mean - std, mean + std,
                        color=COLORS[cond], alpha=0.1,
                        edgecolor='none', zorder=2)
        ax.plot(x, mean, color=COLORS[cond], lw=3,
                label=CONDITION_LABELS[cond], zorder=3)

    # --- Significance band ---
    data_ymin, data_ymax = ax.get_ylim()
    y_range = data_ymax - data_ymin

    bar_h  = y_range * 0.05
    gap    = y_range * 0.03
    base_y = data_ymin - y_range * 0.15

    effect_name = "Brace Effect"
    top    = base_y
    bottom = top - bar_h

    ax.fill_between([0, 100], bottom, top, color='#F2F2F2',
                    zorder=1, clip_on=False, alpha=0.8)

    sig_stats_data = []

    for cluster in si.clusters:
        if cluster.P < alpha:
            ax.fill_between([cluster.endpoints[0], cluster.endpoints[1]],
                            bottom, top, color='#4A90E2',
                            zorder=2, clip_on=False, alpha=0.2)

            ax.text((cluster.endpoints[0] + cluster.endpoints[1]) / 2, bottom,
                    f'p={cluster.P:.3f}', ha='center', va='top',
                    fontproperties=FONT_PVAL, color='#E35B5B')

            sig_stats_data.append({
                "Effect":        effect_name,
                "Start_(%)":     round(cluster.endpoints[0], 2),
                "End_(%)":       round(cluster.endpoints[1], 2),
                "Duration_(%)":  round(cluster.endpoints[1] - cluster.endpoints[0], 2),
                "P_Value":       round(cluster.P, 4)
            })

    # Effect label on the left of the band
    ax.text(-2, (top + bottom) / 2, effect_name, ha='right', va='center',
            fontproperties=FONT_EFFECT, color='#000000')

    # --- Axis labels & cosmetics ---
    x_label = "Stance (%)"
    y_label = Y_LABELS.get(metric_name, metric_name)

    ax.set_xlabel(x_label, fontproperties=FONT_LABEL)
    ax.set_ylabel(y_label, fontproperties=FONT_LABEL)

    ax.set_xlim(0, 100)
    ax.set_ylim(data_ymin, data_ymax)

    leg = ax.legend(loc='lower right', frameon=False, prop=FONT_LEGEND)

    axis_linewidth = 2.0
    ax.spines['left'].set_linewidth(axis_linewidth)
    ax.spines['bottom'].set_linewidth(axis_linewidth)
    ax.tick_params(axis='both', which='major', width=axis_linewidth,
                   length=6, direction='out', labelsize=24)
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    plt.tight_layout()

    # --- Save figure ---
    save_path = os.path.join(OUTPUT_DIR, f"{metric_name}_SPM.png")
    plt.savefig(save_path, bbox_inches='tight')
    plt.close()
    print(f"    [OK] Figure saved: {save_path}")

    # --- Export significance summary CSV ---
    df_sig = pd.DataFrame(sig_stats_data)
    csv_path = os.path.join(OUTPUT_DIR, f"{metric_name}_SPM_Stats_Summary.csv")

    if df_sig.empty:
        df_sig = pd.DataFrame([{
            "Effect": "No significant effect",
            "Start_(%)": "-", "End_(%)": "-",
            "Duration_(%)": "-", "P_Value": "-"
        }])
    df_sig.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"    [CSV] Stats summary: {csv_path}")

    # --- Export F-value curve CSV ---
    zstar_arr = np.full(len(x), si.zstar) if np.isscalar(si.zstar) else si.zstar
    df_curves = pd.DataFrame({
        "Stance_(%)": x,
        "F_Value":    si.z,
        "Threshold":  zstar_arr
    })
    curves_path = os.path.join(OUTPUT_DIR, f"{metric_name}_SPM_Curves_Full.csv")
    df_curves.to_csv(curves_path, index=False, encoding='utf-8-sig')
    print(f"    [CSV] F-value curves: {curves_path}")

    return True


# ==========================================
# 4. Main
# ==========================================
def main():
    print("=" * 60)
    print("  One-Way Repeated Measures ANOVA — SPM")
    print("=" * 60)
    print(f"\n  Data dir:   {BASE_DIR}")
    print(f"  Output dir: {OUTPUT_DIR}")
    print(f"  Conditions: {[CONDITION_LABELS[c] for c in CONDITIONS]}")
    print(f"  Alpha:      {ALPHA}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    sample_dir = os.path.join(BASE_DIR, CONDITIONS[0])
    metric_files = [f.replace('.csv', '') for f in os.listdir(sample_dir) if f.endswith('.csv')]

    print(f"\n  Found {len(metric_files)} metrics")
    print(f"  Metrics: {metric_files}")

    total_processed = 0
    failed = []

    for metric_name in metric_files:
        try:
            if spm_one_way_anova_plot(metric_name):
                total_processed += 1
        except Exception as e:
            print(f"    [FAIL] {metric_name}: {e}")
            failed.append(metric_name)

    print("\n" + "=" * 60)
    print(f"  Done!")
    print(f"  Success: {total_processed}")
    if failed:
        print(f"  Failed:  {len(failed)}")
        for m in failed:
            print(f"    - {m}")
    print(f"\n  Results: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == '__main__':
    main()
