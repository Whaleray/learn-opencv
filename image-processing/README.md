# 基础图像处理（`image-processing`）

本模块集中整理 OpenCV Core 与 NumPy 的二维图像处理实验，覆盖从图像读取、几何变换、HSV 颜色分割到轮廓提取和形态学滤波的完整前置链路。

## 脚本清单

| 文件 | 主题 | 主要输出（写至 `output/`） | 弹窗预览 |
| --- | --- | --- | :---: |
| `test_environment.py` | 验证 OpenCV 与 NumPy 环境 | 终端输出版本号 | 否 |
| `basic_io_and_resize.py` | 图像读取、通道信息、灰度化与缩放 | `original.jpg`、`gray.jpg`、`resized.jpg` | 是 |
| `geometric_transforms.py` | 平移、旋转、翻转与 ROI 裁剪 | `translate.jpg`、`rotate.jpg`、`flip.jpg`、`crop.jpg` | 否 |
| `hsv_color_segmentation.py` | BGR → HSV、蓝/红掩膜及 H·S·V 阈值对照 | 7 张颜色掩膜与前景提取图 | 是 |
| `contour_filtering.py` | 轮廓查找、面积与外接矩形宽高比筛选 | `object_mask.jpg`、`contours.jpg`、`bounding_boxes.jpg` | 是 |
| `morphology_rotated_box.py` | 开运算去噪与最小外接旋转矩形筛选 | `contours.jpg`、`candidate_lights.jpg` | 是 |

## 核心技术要点

1. **图像数据结构与几何变换**
   - OpenCV 彩色图以 `(H, W, 3)` 的 NumPy 数组存储，通道顺序为 **BGR**；裁剪切片 `img[y1:y2, x1:x2]` 遵循先纵轴（行）后横轴（列）、左闭右开的规则。
   - 平移与旋转统一通过 2×3 仿射矩阵 + `cv2.warpAffine()` 实现；翻转通过 `cv2.flip(img, mode)` 控制方向（`1` 水平、`0` 垂直、`-1` 双向）。
2. **HSV 颜色空间分割**
   - 相比 BGR，HSV 将色相（H）与饱和度（S）、明度（V）解耦，更适合在光照变化下筛出特定颜色目标。
   - OpenCV 中 H 取值范围为 `[0, 179]`，红色跨越 `0` 与 `179` 两端，需分别用 `cv2.inRange()` 提取 `[0, 10]` 与 `[170, 179]` 后再做 `cv2.bitwise_or()` 合并。
3. **轮廓筛选与形态学滤波**
   - 先用 `cv2.morphologyEx(..., cv2.MORPH_OPEN, kernel)`（先腐蚀后膨胀）消除孤立噪点，再用 `cv2.findContours()` 提取外轮廓。
   - 相比正外接矩形 `cv2.boundingRect()`，最小外接旋转矩形 `cv2.minAreaRect()` 能直接给出倾斜目标的长宽比与旋转角，更贴合倾斜灯条或细长目标的几何筛选。

## 运行方式

在仓库根目录或本目录下直接运行即可（脚本会自动创建 `output/`）：

```powershell
python image-processing/geometric_transforms.py
python image-processing/hsv_color_segmentation.py
python image-processing/contour_filtering.py
python image-processing/morphology_rotated_box.py
```
