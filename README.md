# Dengdingsheng — 步态生物力学数据分析项目

本项目用于分析不同护具条件下跑步步态的生物力学数据，包含数据预处理、特征提取和统计分析的完整流程。

## 项目结构

```
Dengdingsheng/
├── Code/                          # 所有分析脚本
│   ├── All_Joints_Huizong.py      # 全关节数据汇总
│   ├── IK_Knee_Angle_Huizong.py   # 膝关节IK数据汇总
│   ├── Average_Trials.py          # 多Trial平均处理
│   ├── Cal_MaxMinValue.py         # 计算最大值/最小值
│   ├── Cal_Range.py               # 计算关节活动范围 (ROM)
│   ├── OneWay_Anova_BarPlot.py    # 单因素方差分析 + 柱状图
│   ├── OneWay_Anova_SPM.py        # 单因素方差分析 + SPM图
│   └── reference/                 # 参考代码（不参与主流程）
│
├── CSV/                           # 数据目录
│   ├── input_data/                # 原始输入数据
│   │   └── {受试者}/
│   │       ├── ik/                # IK关节角度数据
│   │       └── id/                # ID力矩/力数据
│   │
│   ├── output_data/               # 汇总后的数据（按护具分组）
│   │   ├── zs/                    # 无护具正手
│   │   ├── zst/                   # 弹性护膝
│   │   ├── zsg/                   # 刚性护膝
│   │   └── zsb/                   # 髌骨带
│   │
│   ├── cha_value/                 # 特征值分析结果
│   │   ├── output_data_features/  # Max/Min/Range特征值
│   │   └── statistical_results/   # 方差分析统计结果
│   │
│   └── spm_value/                 # SPM分析结果
│       ├── interpolat_data/       # 插值后的原始数据
│       ├── output_data_average/   # Trial平均后的数据
│       └── SPM_Results/           # SPM分析输出（图片+CSV）
│
└── Data/                          # 其他数据文件
```

## 数据处理流程

### 1. 数据汇总

将各受试者的原始数据按护具类型分组汇总。

| 脚本 | 功能 | 输入 | 输出 |
|------|------|------|------|
| `IK_Knee_Angle_Huizong.py` | 汇总膝关节IK数据 | `input_data/{受试者}/ik/` | `output_data/{护具}/` |
| `All_Joints_Huizong.py` | 汇总全部关节IK+ID数据 | `input_data/{受试者}/ik/` 和 `id/` | `output_data/{护具}/` |

**护具类型编码：**
- `zs` — 无护具正手（对照组）
- `zst` — 弹性护膝
- `zsg` — 刚性护膝
- `zsb` — 髌骨带

### 2. Trial平均

对同一受试者在相同护具条件下的多次Trial取平均，消除试验间变异。

| 脚本 | 功能 | 输入 | 输出 |
|------|------|------|------|
| `Average_Trials.py` | 多Trial按受试者平均 | `spm_value/interpolat_data/` | `spm_value/output_data_average/` |

### 3. 特征提取

从连续步态曲线中提取峰值特征，用于点值统计分析。

| 脚本 | 功能 | 输入 | 输出 |
|------|------|------|------|
| `Cal_MaxMinValue.py` | 计算最大值和最小值 | `output_data/{护具}/` | `output_data_features/` |
| `Cal_Range.py` | 计算关节活动范围 (ROM) | `output_data/{护具}/` | `cha_value/output_data_features/` |

**输出格式：** 每行为一个受试者，每列为一种护具条件（适合单因素方差分析）。

### 4. 统计分析与可视化

| 脚本 | 功能 | 分析方法 | 输出 |
|------|------|----------|------|
| `OneWay_Anova_BarPlot.py` | 柱状图 + 事后检验 | 单因素重复测量ANOVA（pingouin） | 柱状图 (PNG/PDF) + 统计CSV |
| `OneWay_Anova_SPM.py` | SPM统计参数映射图 | SPM单因素ANOVA（spm1d） | SPM图 (PNG) + F值曲线CSV + 显著性区间CSV |

## 依赖环境

```bash
pip install pandas numpy matplotlib spm1d pingouin
```

| 库 | 用途 |
|----|------|
| `pandas` | 数据读写与处理 |
| `numpy` | 数值计算 |
| `matplotlib` | 图表绑制 |
| `spm1d` | SPM统计参数映射分析 |
| `pingouin` | 重复测量方差分析与事后检验 |

## 快速开始

按以下顺序运行脚本：

```bash
# Step 1: 汇总数据
python Code/All_Joints_Huizong.py

# Step 2: Trial平均（SPM分析用）
python Code/Average_Trials.py

# Step 3: 提取特征值
python Code/Cal_MaxMinValue.py
python Code/Cal_Range.py

# Step 4: 统计分析与绘图
python Code/OneWay_Anova_BarPlot.py   # 柱状图
python Code/OneWay_Anova_SPM.py       # SPM图
```

## 受试者信息

数据来自11名受试者：CYT, DDS, FBS, HBX, LX, LYK, LZY, SYX, WKW, ZHC, ZJL

每名受试者在4种护具条件下各完成多次跑步试验，采集步态生物力学数据。

## 分析指标

### IK（逆运动学）— 关节角度
- 骨盆：前倾 (pelvis_tilt)、侧倾 (pelvis_list)、旋转 (pelvis_rotation)、位移 (pelvis_tx/ty/tz)
- 下肢：髋屈曲/内收/旋转、膝关节角度、踝关节角度、距下关节角度

### ID（逆动力学）— 关节力矩/力
- 骨盆力矩/力：tilt、list、rotation（力矩）；tx、ty、tz（力）
- 下肢力矩：髋、膝、踝、距下关节
