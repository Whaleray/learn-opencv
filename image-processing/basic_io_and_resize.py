
import cv2
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 1. 创建输出文件夹
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 2. 读取图片
img = cv2.imread(os.path.join(BASE_DIR, "images", "test.jpg"))

if img is None:
    print("图片读取失败，请检查路径！")
    exit()

print("图片读取成功！")

# 3. 输出原图信息
print("原图 shape:", img.shape)
print("原图 dtype:", img.dtype)

height, width, channels = img.shape

print("图片高度:", height)
print("图片宽度:", width)
print("图片通道数:", channels)

# 4. 读取指定像素
pixel = img[100, 100]
print("该像素的 BGR 值:", pixel)

# 5. 提取颜色通道
blue = img[:, :, 0]
green = img[:, :, 1]
red = img[:, :, 2]

# 6. 灰度转换
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

print("灰度图 shape:", gray.shape)
print("灰度图 dtype:", gray.dtype)

# 7. 图片缩放
resized = cv2.resize(img, None, fx=0.5, fy=0.5)

print("缩放图 shape:", resized.shape)

# 8. 保存图片
success1 = cv2.imwrite(os.path.join(OUTPUT_DIR, "original.jpg"), img)
success2 = cv2.imwrite(os.path.join(OUTPUT_DIR, "gray.jpg"), gray)
success3 = cv2.imwrite(os.path.join(OUTPUT_DIR, "resized.jpg"), resized)

if(success1):
    print("got original image!")
if(success2):
    print("got gray image!")
if(success3):
    print("got resized image!")

# 9. 显示图片
cv2.imshow("Original", img)
cv2.imshow("Gray", gray)
cv2.imshow("Resized", resized)

cv2.waitKey(0)
cv2.destroyAllWindows()

print("图像读取、灰度转换与缩放任务完成！")
