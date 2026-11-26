# OpenCV 学习记录

从图像读取、颜色分割和轮廓提取开始，逐步练习相机投影，把这些方法用到一个完整的视觉项目中。

## 项目 · 装甲板视觉考核

项目包含两个阶段的讲解版脚本、实拍样图和演示视频。启动方式和素材来源见[项目说明](armor-plate-vision/README.md)。

| 阶段 | 演示内容 |
| --- | --- |
| [识别与位姿解算](armor-plate-vision/第一阶段_装甲板识别与解算.py) | 从单张图像检测灯条、识别编号，估算装甲板相对相机的位置和朝向。 |
| [匀速预测与误差对照](armor-plate-vision/第二阶段_匀速直线预测.py) | 用视频中最近 10 帧的位置估计速度，预测约 0.2 秒后的位置，再和后续观测比较。 |

## 每日练习

| 目录 | 主题 | 脚本 |
| --- | --- | --- |
| [Day 01](Day01/) | 图像读取、灰度转换和缩放 | [图像处理](Day01/main.py) |
| [Day 02](Day02/) | 几何变换与颜色检测 | [几何变换](Day02/main.py) · [颜色检测](Day02/color_detect.py) |
| [Day 03](Day03/) | HSV 颜色分割 | [颜色分割](Day03/color_detect.py) |
| [Day 04](Day04/) | 轮廓与外接矩形 | [轮廓检测](Day04/contour_detect.py) |
| [Day 05](Day05/) | 形态学处理 | [形态学操作](Day05/morphology.py) |
| [Day 06](Day06/) | 图像检测练习 | [检测脚本](Day06/detector.py) |
| [Day 07](Day07/) | 针孔相机投影与反投影 | [相机模型](Day07/camera_model.py) |

## 快速开始

用安装了 `opencv-python` 和 `numpy` 的 Python 环境运行。每日练习请先进入对应的 `DayXX/` 目录，让 `images/` 下的示例图片可以被脚本找到。

```powershell
cd Day01
python main.py
```

Day 01 会显示原图、灰度图和缩放图，并把结果保存到 `output/`。运行 Day 02 的脚本前，先在 `Day02/` 下创建 `output/`，用于保存输出图片。
