# Day 02 - OpenCV 几何变换

## 1. 项目简介

本项目是 OpenCV 入门学习的第二阶段实践项目，主要学习如何使用 OpenCV 和 NumPy 对图像进行基本的几何变换。

通过本项目，完成了图像平移、旋转、翻转和裁剪四种操作，并将处理后的图像保存到本地。

## 2. 项目功能

本项目实现了以下功能：

| 功能 | 实现方式 | 说明 |
|---|---|---|
| 图像读取 | `cv2.imread()` | 读取本地图片 |
| 图像平移 | `cv2.warpAffine()` | 控制图像在水平和垂直方向上的移动 |
| 图像旋转 | `cv2.getRotationMatrix2D()` | 设置旋转中心、角度和缩放比例 |
| 图像翻转 | `cv2.flip()` | 支持水平翻转、垂直翻转和双向翻转 |
| 图像裁剪 | NumPy 切片 | 根据指定坐标截取图像区域 |
| 图像保存 | `cv2.imwrite()` | 将处理后的图片保存到本地 |

## 3. 项目结构

```text
Day02_OpenCV_Geometric/
│
├── images/
│   └── test.jpg
│
├── output/
│   ├── translate.jpg
│   ├── rotate.jpg
│   ├── flip.jpg
│   └── crop.jpg
│
└── main.py
```

- `images/`：存放原始图片。
- `output/`：存放几何变换后的图片。
- `main.py`：项目主程序，包含图像处理函数和程序入口。

## 4. 环境依赖

- Python 3.10
- OpenCV
- NumPy

安装依赖：

```bash
pip install opencv-python numpy
```

## 5. 运行方法

在项目根目录下运行：

```bash
python main.py
```

程序会自动读取 `images/test.jpg`，执行四种几何变换，并将结果保存到 `output/` 文件夹。

## 6. 核心实现

### 6.1 图像平移

通过构造 2×3 仿射变换矩阵，实现图像在水平和垂直方向上的移动。

```python
M = np.float32([[1,0,tx],
                [0,1,ty]])
translate = cv2.warpAffine(img,M,(img.shape[1],img.shape[0]))
```

其中：
- `tx`：水平方向的平移量。
- `ty`：垂直方向的平移量。

### 6.2 图像旋转

使用 `cv2.getRotationMatrix2D()` 生成旋转矩阵，再通过 `cv2.warpAffine()` 完成旋转。

```python
M = cv2.getRotationMatrix2D(
    (img.shape[1]/2,img.shape[0]/2),
    angle,
    scale
)
rotate = cv2.warpAffine(img,M,(img.shape[1],img.shape[0]))
```

### 6.3 图像翻转

使用 `cv2.flip()` 实现图像翻转。

```python
flipped = cv2.flip(img,mode)
```

其中：
- `mode=1`：水平翻转。
- `mode=0`：垂直翻转。
- `mode=-1`：水平和垂直方向同时翻转。

### 6.4 图像裁剪

使用 NumPy 数组切片截取指定区域。

```python
cropped = img[y1:y2,x1:x2]
```

需要注意，NumPy 切片采用左闭右开的区间形式。

## 7. 学习收获

通过本项目，掌握了以下知识：

1. 理解 OpenCV 图像的基本数据结构，包括 `shape`、`dtype` 和 BGR 通道顺序。
2. 理解图像坐标系以及图像的行列索引方式。
3. 掌握仿射变换矩阵的基本结构。
4. 掌握图像平移、旋转、翻转和裁剪的基本实现方法。
5. 学会将图像处理操作封装成独立函数。
6. 学会处理图像读取失败、裁剪参数错误和图片保存结果等基本问题。
7. 初步掌握 Python 项目的函数组织方式和 `main()` 程序入口。

## 8. 项目总结

本项目完成了 OpenCV 基础几何变换的实践，初步建立了从读取图像、处理图像到保存结果的完整工作流程。

后续将继续学习 OpenCV 的图像处理技术，并通过更多实践项目提高独立编程和解决问题的能力。