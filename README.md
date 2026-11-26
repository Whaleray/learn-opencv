# OpenCV 学习记录

| 目录 | 内容 | 脚本 |
| --- | --- | --- |
| `Day01` | 图像读取、灰度和缩放 | `main.py` |
| `Day02` | 几何变换与颜色检测 | `main.py`、`color_detect.py` |
| `Day03` | HSV 颜色分割 | `color_detect.py` |
| `Day04` | 轮廓与外接矩形 | `contour_detect.py` |
| `Day05` | 形态学处理 | `morphology.py` |
| `Day06` | 图像检测练习 | `detector.py` |
| `Day07` | 针孔相机投影与反投影演示 | `camera_model.py` |

## 项目

- [装甲板视觉考核](armor-plate-vision/)包括单张图像的装甲板识别与位姿解算，以及视频中的匀速预测与误差对照。目录中有两阶段的讲解版脚本、演示素材和运行说明。

## 运行

使用安装了 NumPy 和 OpenCV（`opencv-python`）的 Python 环境。先进入对应的 `DayXX/` 目录，再运行脚本，让 `images/` 等相对路径正确解析。

```powershell
cd Day01
python main.py
```

Day02 里的脚本需要先在该目录下建一个 `output/` 文件夹，才能保存结果。原项目 `Day08` 尚为空。
