# learn-opencv

![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x%20%2F%205.x-5c3ee8?style=flat-square&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Array%20%26%20Linear%20Algebra-013243?style=flat-square&logo=numpy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)

按**计算机视觉技术栈**组织的 OpenCV 实战仓库，覆盖从基础图像处理、相机几何与标定解算，到 **RoboMaster 装甲板识别、位姿解算与运动预测**的完整工程链路。

---

## 视觉效果预览

| 第一阶段 · 装甲板识别与 3D 位姿解算（实拍参考帧） | 第二阶段 · 0.2 s 匀速直线前向预测（合成验证视频） |
| :---: | :---: |
| ![Armor Stage 1 Pose](assets/armor_stage1_pose.png) | ![Armor Stage 2 Prediction](assets/armor_stage2_prediction.png) |
| HSV 灯条配对 + 数字模板匹配 + `solvePnP`（重投影误差 `0.81 px`） | 最近 10 帧线性拟合速度，前向预测平均差 `0.38 mm`（静止基准 `20.20 mm`） |

<p align="center">
  <img src="assets/camera_undistort_compare.png" alt="Camera Calibration Undistortion Comparison" width="96%" />
  <br />
  <sub>多视角棋盘格相机标定与畸变校正对比（10 张合成视图，全局重投影 RMS <code>0.071 px</code>）</sub>
</p>

---

## 技术栈链路

```mermaid
flowchart LR
    A["image-processing<br/>图像读写 / 仿射变换 / HSV 分割 / 轮廓与形态学"] --> B["camera-geometry<br/>针孔模型 / 多视角标定 / 去畸变 / PnP 解算"]
    B --> C["armor-plate-vision<br/>灯条配对原型 / 装甲板识别与位姿 / 运动预测"]
```

---

## 模块导航

### 1. 基础图像处理 · [`image-processing/`](image-processing/README.md)

聚焦 OpenCV Core + NumPy 的经典二维图像处理流水线：

| 脚本 | 技术主题 | 核心 API / 知识点 |
| --- | --- | --- |
| [`test_environment.py`](image-processing/test_environment.py) | 环境自检 | 检查 OpenCV 与 NumPy 版本 |
| [`basic_io_and_resize.py`](image-processing/basic_io_and_resize.py) | 图像 I/O、通道与缩放 | `imread` / `cvtColor` / `resize` / BGR 通道切片 |
| [`geometric_transforms.py`](image-processing/geometric_transforms.py) | 二维仿射几何变换 | `warpAffine` / `getRotationMatrix2D` / `flip` / ROI 裁剪 |
| [`hsv_color_segmentation.py`](image-processing/hsv_color_segmentation.py) | HSV 色彩空间分割 | `inRange` / 红色双区间合并 / H·S·V 阈值敏感性对比 |
| [`contour_filtering.py`](image-processing/contour_filtering.py) | 轮廓提取与几何筛选 | `findContours` / `contourArea` / `boundingRect` 面积与宽高比过滤 |
| [`morphology_rotated_box.py`](image-processing/morphology_rotated_box.py) | 形态学滤波与旋转外接矩形 | `morphologyEx(MORPH_OPEN)` / `minAreaRect` / `boxPoints` |

### 2. 相机几何与三维视觉 · [`camera-geometry/`](camera-geometry/README.md)

聚焦 `calib3d` 与三维重建基础，建立像素坐标与真实三维空间的映射：

| 脚本 | 技术主题 | 核心 API / 知识点 |
| --- | --- | --- |
| [`pinhole_projection.py`](camera-geometry/pinhole_projection.py) | 针孔相机投影与反投影 | 内参矩阵 `K`、3D → 2D 投影、`K⁻¹` 反投影射线与深度恢复 |
| [`chessboard_single_view.py`](camera-geometry/chessboard_single_view.py) | 单图棋盘格内角点检测 | `findChessboardCornersSB` / 构造 `Z = 0` 三维角点模板 |
| [`generate_synthetic_chessboard.py`](camera-geometry/generate_synthetic_chessboard.py) | 可复现畸变棋盘格渲染器 | 已知 `K` 与 5 项畸变系数，通过逆向重映射生成 10 组多姿态测试图 |
| [`camera_calibration.py`](camera-geometry/camera_calibration.py) | 多视角相机标定与去畸变 | `calibrateCamera` / `projectPoints` RMSE / `undistort` / YAML 持久化 |
| [`pnp_pose_demo.py`](camera-geometry/pnp_pose_demo.py) | PnP 位姿解算与扰动敏感性 | `solvePnP` / `Rodrigues` / 30 cm vs 120 cm 单像素角点误差放大实验 |

### 3. RoboMaster 装甲板视觉 · [`armor-plate-vision/`](armor-plate-vision/README.md)

将前两个模块的能力组合成完整的两阶段装甲板视觉项目（含早期灯条配对原型）：

| 文件 | 阶段 / 作用 | 说明 |
| --- | --- | --- |
| [`prototype/lightbar_matcher.py`](armor-plate-vision/prototype/lightbar_matcher.py) | 灯条检测与配对原型 | 蓝灯条分割、长轴角度估计、双灯条几何配对与四角点导出 |
| [`第一阶段_装甲板识别与解算.py`](armor-plate-vision/第一阶段_装甲板识别与解算.py) | 识别 + 数字匹配 + PnP | 单帧识别红/蓝装甲板与编号，计算 3D 位置与姿态坐标轴，支持 `--calibrate` 标定入口 |
| [`第二阶段_匀速直线预测.py`](armor-plate-vision/第二阶段_匀速直线预测.py) | 滑动窗口运动预测 | 基于最近 10 帧位姿观测线性拟合速度，前向预测 0.2 s 位置并与后续真实观测对比误差 |

---

## 快速开始

### 安装依赖

```powershell
python -m pip install -r requirements.txt
```

### 运行示例（仓库根目录直接执行）

所有脚本均基于自身文件目录定位素材与 `output/` 目录，从仓库根目录即可直接启动：

```powershell
# 1. 环境自检
python image-processing/test_environment.py

# 2. 多视角相机标定（合成棋盘格，无需弹窗）
python camera-geometry/camera_calibration.py

# 3. PnP 位姿解算与 1 px 角点扰动实验（纯终端输出）
python camera-geometry/pnp_pose_demo.py

# 4. 装甲板第一阶段：识别与位姿解算
python armor-plate-vision/第一阶段_装甲板识别与解算.py

# 5. 装甲板第二阶段：匀速直线前向预测
python armor-plate-vision/第二阶段_匀速直线预测.py
```

> 提示：`image-processing/` 下除 `test_environment.py`、`geometric_transforms.py` 外的脚本会弹出 `cv2.imshow` 预览窗口，按任意键关闭。

---

## 仓库结构

```text
learn-opencv/
├── image-processing/         # 图像基础、仿射变换、HSV 分割、轮廓与形态学
├── camera-geometry/          # 针孔模型、棋盘格标定、畸变校正与 PnP 实验
├── armor-plate-vision/       # RoboMaster 装甲板灯条原型与两阶段识别/预测项目
│   └── prototype/            # 灯条分割与几何配对原型
├── assets/                   # README 展示用的实测结果图
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 说明与许可

- **实测与合成边界**：`camera-geometry/config/camera.yaml` 与 `armor-plate-vision/第二阶段_原视频.mp4` 为合成实验数据，仅用于算法流程与误差链路验证；第一阶段实拍图采用参考相机参数估算位姿，用于真实硬件部署前须先用真实摄像头标定。
- **许可协议**：本仓库自研代码采用 [MIT License](LICENSE)；`armor-plate-vision/` 中引用的实拍样图源自深圳大学 RobotPilots 公开测试视频，遵循其附带的 MIT License（详见 [`armor-plate-vision/README.md`](armor-plate-vision/README.md#素材许可)）。
