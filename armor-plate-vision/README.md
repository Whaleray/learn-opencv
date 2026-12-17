# RoboMaster 装甲板视觉：识别、位姿解算与运动预测

本模块包含两阶段完整装甲板视觉脚本，以及早期在 `prototype/` 中的蓝灯条检测与几何配对原型：

- **第一阶段（`第一阶段_装甲板识别与解算.py`）**：基于实拍样图完成灯条提取、配对、数字编号识别和 3D 位姿解算。
- **第二阶段（`第二阶段_匀速直线预测.py`）**：基于 90 帧合成匀速视频，利用最近 10 帧位姿拟合速度并做 0.2 s 前向位置预测与误差对照。
- **早期原型（`prototype/lightbar_matcher.py`）**：独立的 HSV 蓝灯条分割、长轴角度估计、几何配对和候选四角点输出脚本。

| 第一阶段实测输出 | 第二阶段预测对照帧（#44） |
| :---: | :---: |
| ![Stage 1 Pose](../assets/armor_stage1_pose.png) | ![Stage 2 Prediction](../assets/armor_stage2_prediction.png) |

---

## 1. 运行环境

在仓库根目录安装依赖即可（已在 Windows Python 3.12 + OpenCV 5.0.0 验证通过）：

```powershell
python -m pip install -r requirements.txt
```

## 2. 启动方式

两个主脚本均可直接运行，默认自动读取同目录下的随包素材并在终端打印输出路径：

| 阶段 | 运行脚本 | 默认输入素材 | 生成输出（本地，已 gitignore） |
| --- | --- | --- | --- |
| 第一阶段 · 识别与位姿 | `第一阶段_装甲板识别与解算.py` | `第一阶段_清晰实拍.png` | `第一阶段_标注结果.png` |
| 第二阶段 · 匀速预测 | `第二阶段_匀速直线预测.py` | `第二阶段_原视频.mp4` | `第二阶段_预测演示.mp4` |
| 灯条配对原型 | `prototype/lightbar_matcher.py` | `prototype/images/test.jpg` | `prototype/output/*` |

在仓库根目录执行：

```powershell
python armor-plate-vision/第一阶段_装甲板识别与解算.py
python armor-plate-vision/第二阶段_匀速直线预测.py
```

或在 `armor-plate-vision/` 目录下直接运行对应脚本（PyCharm 右键运行亦可）。

## 3. 素材说明与自定义参数

- **第一阶段实拍图**：`第一阶段_清晰实拍.png` 截取自深圳大学 RobotPilots 公开测试视频《远处旋转平移.avi》约第 3.73 秒（经裁剪、放大与提亮）。对应的参考相机内参与灯条尺寸位于 `recorded_reference()` 中，因此画面会将该位姿明确标为估算值（`est.`）。[实拍素材发布页](https://github.com/SZURPVision/26_NNDeployment_Lib_and_Detection_Models#42-测试视频)
- **第二阶段合成视频**：`第二阶段_原视频.mp4` 为 90 帧、30 FPS 的 H.264 未标注合成视频，调用第一阶段的 `demo_parameters()` 获取配套虚拟相机参数；预测窗口与前向时长由脚本顶部的 `WINDOW = 10` 和 `AHEAD_SECONDS = 0.2` 控制。

替换为自己的实拍素材时：

| 替换对象 | 配置方法 |
| --- | --- |
| 自定义图片 | 运行第一阶段时传入图片路径；计算真实位姿需同时提供 `--camera`（标定 JSON）和 `--board-mm`（四角点实测宽高，单位 mm）。 |
| 自定义视频 | 修改第二阶段脚本顶部的 `VIDEO`、`CAMERA_JSON`、`BOARD_MM` 以及 `TARGET_COLOR`、`TARGET_NUMBER`（建议固定相机、固定帧率且目标可持续识别）。 |
| 生成标定 JSON | 若只有棋盘格照片，可使用第一阶段内置的 `--calibrate` 入口生成 `相机标定.json`，运行 `python armor-plate-vision/第一阶段_装甲板识别与解算.py --help` 查看完整参数。 |

## 4. 关键结果解读

- **第一阶段**：在 HSV 空间提取并配对灯条，透视拉正板面后匹配数字字形，再结合 3D–2D 四角对应与 `SOLVEPNP_IPPE` / `solvePnPRefineLM` 求解位置与朝向。实测样图检出 `RED 2`，重投影误差 `0.81 px`。
- **第二阶段**：画面叠加四类视觉标记——**绿点**为当前帧实测中心，**青色箭头**为当前帧对 0.2 s 后的新预测，**橙色十字**为 0.2 s 前对当前帧的历史预测，**紫圈**为不预测（保持原位）基准。在 75 次有效对照中，匀速预测平均误差为 **`0.38 mm`**，静止基准平均误差为 **`20.20 mm`**（急停、变向或遮挡中断时误差会上升）。

---

## 素材许可

以下为实拍素材来源仓库附带的许可声明：

```text
MIT License

Copyright (c) 2026 SZURPVision

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
