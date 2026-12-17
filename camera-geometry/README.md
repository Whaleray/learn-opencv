# 相机几何、标定与 PnP 位姿解算（`camera-geometry`）

本模块对应 OpenCV `calib3d` 与三维视觉基础，完整走通**针孔投影 → 多视角棋盘格标定与去畸变 → PnP 位姿反求与误差敏感性分析**三步核心链路。

## 脚本清单

| 文件 | 主题 | 说明 |
| --- | --- | --- |
| `pinhole_projection.py` | 针孔相机投影与反投影 | 构造内参矩阵 `K`，将三维点投影到像素平面并绘制 `output/projection.png`，再演示 `K⁻¹` 反投影射线与已知深度下的三维点恢复 |
| `chessboard_single_view.py` | 单图棋盘格角点检测 | 读取 `images/chessboard.jpg`，使用 `cv2.findChessboardCornersSB` 检测 9×6 内角点并构造 `Z = 0` 的 54 点三维模板 |
| `generate_synthetic_chessboard.py` | 合成畸变棋盘格生成 | 使用已知内参 `K` 与 5 项畸变参数渲染 10 张不同姿态的 1280×960 棋盘格图（`images/synthetic/`），目标文件已存在时停止以防覆盖 |
| `camera_calibration.py` | 多视角标定与畸变校正 | 批量检测内角点、`calibrateCamera()` 拟合 `K` / `dist` / 外参、计算逐图与全局重投影 RMSE、输出去畸变对比图并写入 OpenCV YAML |
| `pnp_pose_demo.py` | PnP 解算与单像素扰动实验 | 以 20 cm × 10 cm 平面目标演示 `solvePnP()` 反求 `rvec`/`tvec`，对比 30 cm 与 120 cm 处仅偏移 1 px 导致的位姿误差放大 |

---

## 相机标定实验（`camera_calibration.py`）

默认使用 `images/synthetic/` 中的 10 张带 `SYNTHETIC` 标识的棋盘格图像跑通全流程。**默认生成的 `config/camera.yaml` 是模拟相机拟合结果，不能直接用于真实摄像头。**

### 直接运行（合成数据）

```powershell
python camera-geometry/camera_calibration.py
```

脚本无需图形窗口，运行后会输出：
- `output/calibration_synthetic/corners/`：10 张内角点连线图
- `output/calibration_synthetic/undistort/`：10 张原图 vs 去畸变对比图
- `config/camera.yaml`：数据来源、图像尺寸、方格边长、`K`、`dist`、全局 RMS 及每张视图的外参与 RMSE

### 核心流程摘要

1. **读图与亚像素角点检测**：先读取文件字节再经 `cv2.imdecode()` 解码（兼容 Windows 中文路径），调用 `cv2.findChessboardCornersSB(gray, (9, 6))` 检测 54 个内角点（10×7 方格）。
2. **建立 3D–2D 对应**：以第一个内角点为原点、棋盘所在平面为 `Z = 0`，按方格边长 `s = 25 mm` 构造 `(54, 3)` 模板点并与检测像素一一对应。
3. **联合标定与重投影验证**：调用 `cv2.calibrateCamera()` 求解内参 `K`、畸变 `[k1, k2, p1, p2, k3]` 与每图外参 `(rvec, tvec)`，再用 `cv2.projectPoints()` 核算逐图 RMSE 与全局 RMS。
4. **畸变校正与原子写入**：通过 `cv2.undistort()` 生成原图/校正对比图，并使用 `cv2.FileStorage` 原子写入 YAML。

### 实测验证结果（OpenCV 5.0.0）

- 合成数据 10/10 视图全部检出（每张 54 个内角点），全局重投影 **RMS = `0.070966 px`**（单图 RMSE：`0.034203–0.125541 px`）。
- 合成真值 `(fx, fy, cx, cy) = (1020, 1010, 630, 474)` px，标定拟合结果约 `(1019.837, 1009.878, 629.713, 473.568)` px。

### 换用真实摄像头标定

将同一摄像头、固定分辨率和焦距的实拍棋盘格放入独立文件夹（覆盖不同画面位置和倾斜角度），把 `--square-mm` 替换为实测方格边长（毫米）：

```powershell
python camera-geometry/camera_calibration.py --images "camera-geometry/images/captured" --data-source captured --square-mm 25
```

实拍模式会写入 `config/camera_captured.yaml` 和 `output/calibration_captured/`。

---

## PnP 位姿解算与敏感性实验（`pnp_pose_demo.py`）

```powershell
python camera-geometry/pnp_pose_demo.py
```

在无噪声投影下，`solvePnP()` 可以精确恢复深度（30 cm / 120 cm）与 `0.000°` 倾斜角；仅将右上角 `B` 向右扰动 **1 px** 后：
- **近距 30 cm**：深度估为 `29.97 cm`，封面倾斜角偏差 `0.433°`。
- **远距 120 cm**：深度估为 `119.202 cm`，封面倾斜角偏差放大至 **`7.716°`**。

这直观解释了为什么在远距离装甲板视觉解算中，亚像素角点精度与相机标定质量会直接决定位姿稳定性。

参考文档：[OpenCV Calib3d API](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)
