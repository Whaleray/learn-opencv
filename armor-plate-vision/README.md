# 装甲板视觉考核

第一阶段用一张实拍图演示装甲板识别和位姿解算，第二阶段用一段生成的匀速视频演示运动预测。

## 1. 运行环境

需要 Python，以及安装在同一个 Python 环境里的 `opencv-python` 和 `numpy`。本包已在 Windows 的 Python 3.12 和 OpenCV 5.0.0 环境运行验证。

如果 PyCharm 已经选中了装有这两个库的 `opencv` 环境，可以直接运行。缺库时，在激活该环境的终端执行：

```powershell
python -m pip install opencv-python numpy
```

## 2. 启动方式

1. 把 ZIP **完整解压**，在 PyCharm 打开解压后的项目文件夹。
2. 选择装有上述依赖的 Python 解释器。
3. 右键点击要展示的 Python 文件，选择「运行」。两个脚本都可以单独启动，使用随包素材时控制台无需输入任何内容。

| 要演示的内容 | 运行这个文件 | 程序读取的素材 | 程序生成的结果 |
| --- | --- | --- | --- |
| 第一阶段 · 识别与位姿 | `第一阶段_装甲板识别与解算.py` | `第一阶段_清晰实拍.png` | `第一阶段_标注结果.png` |
| 第二阶段 · 匀速预测 | `第二阶段_匀速直线预测.py` | `第二阶段_原视频.mp4` | `第二阶段_预测演示.mp4` |

表中的两份素材与两个脚本放在**同一目录**。第一阶段输出写到 PyCharm 运行配置的工作目录，第二阶段输出写到脚本旁边。两次运行都会在终端打印结果的完整路径。

也可以在解压目录下打开终端，用同一个 Python 环境直接执行：

```powershell
python "第一阶段_装甲板识别与解算.py"
python "第二阶段_匀速直线预测.py"
```

## 3. 配置和素材位置

**使用包内素材时，参数已经填好。** 两个阶段都直接运行对应脚本即可。

- **第一阶段实拍图。** `第一阶段_清晰实拍.png` 取自深圳大学 RobotPilots 发布的《远处旋转平移.avi》约第 3.73 秒，经过裁剪、放大和提亮。对应的参考相机参数和板尺寸写在第一阶段脚本的 `recorded_reference()` 函数里，因此画面将实拍位姿标为估算。 [实拍素材发布页](https://github.com/SZURPVision/26_NNDeployment_Lib_and_Detection_Models#42-测试视频)
- **第二阶段原视频。** `第二阶段_原视频.mp4` 是生成的未标注输入，采用 H.264 编码，共 90 帧、30 FPS。第二阶段调用第一阶段的 `demo_parameters()` 取得配套的虚拟相机参数。预测使用的帧数和时间间隔写在第二阶段脚本顶部的 `WINDOW` 和 `AHEAD_SECONDS`。

需要用自己的素材时：

| 想换什么 | 需要在哪里设置 |
| --- | --- |
| 自己的照片 | 运行第一阶段时传入图片路径。要算位姿，再同时传入 `--camera` 对应的标定 JSON 路径和 `--board-mm` 实测宽高。尺寸量的是用于解算的四角之间的宽和高，单位为毫米。 |
| 自己的视频 | 在第二阶段脚本顶部填 `VIDEO` 视频路径、`CAMERA_JSON` 标定 JSON 路径、`BOARD_MM` 实测宽高，以及 `TARGET_COLOR` 和 `TARGET_NUMBER`。展示时选固定相机、固定帧率、画面内可持续识别同一块板的视频。 |

如果手里只有棋盘格照片，可以用第一阶段脚本的 `--calibrate` 入口生成 `相机标定.json`。运行 `python "第一阶段_装甲板识别与解算.py" --help` 可查看棋盘格和图片输入参数。

## 4. 演示时看哪几个结果

- **第一阶段**看标注图上的红色 2 号、四角和表示朝向的三根坐标轴。程序在 HSV 中筛出灯条并配对，把板面拉正后比对数字字形，最后将四个像素角点与实物角点对应，用 PnP 求板相对相机的位置和朝向。终端的重投影误差表示角点投回图像后的贴合程度。
- **第二阶段**暂停在画面显示的第 45 帧。青色箭头是刚算出的第 51 帧预测，橙色十字是第 39 帧对第 45 帧的预测，绿点是第 45 帧的观测，紫圈是把第 39 帧的位置原样当作第 45 帧位置的基准。程序用最近 10 帧拟合速度，预测 0.2 秒后的位置，并与后续检测对照。急停、变向和检测中断都会影响预测结果。

## 素材许可

以下为实拍素材发布仓库附带的许可文本。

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
