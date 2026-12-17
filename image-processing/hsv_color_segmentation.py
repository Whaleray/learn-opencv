
import cv2
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 1. 创建输出目录
os.makedirs(OUTPUT_DIR,exist_ok=True)

# 2. 读取图片
img = cv2.imread(os.path.join(BASE_DIR, "images", "test.jpg"))

if img is None:
    print("图片读取失败！")
    raise SystemExit

# 3. BGR 转 HSV
hsv = cv2.cvtColor(img,cv2.COLOR_BGR2HSV)

# 4. 输出图像信息
print("BGR shape:",img.shape)
print("HSV shape:",hsv.shape)
print("BGR dtype:",img.dtype)
print("HSV dtype:",hsv.dtype)

print("BGR pixel:",img[100,100])
print("HSV pixel:",hsv[100,100])

# ==============================
# 5. 蓝色分割
# ==============================

lower_blue = np.array([90,80,50])
upper_blue = np.array([130,255,255])

blue_mask = cv2.inRange(hsv,lower_blue,upper_blue)

# 提取蓝色区域
blue_result = cv2.bitwise_and(img,img,mask=blue_mask)

# ==============================
# 6. 红色分割
# ==============================

lower_red1 = np.array([0,80,50])
upper_red1 = np.array([10,255,255])

lower_red2 = np.array([170,80,50])
upper_red2 = np.array([179,255,255])

# 分别生成两个红色掩膜
red_mask1 = cv2.inRange(hsv,lower_red1,upper_red1)
red_mask2 = cv2.inRange(hsv,lower_red2,upper_red2)

# 合并两个红色掩膜
red_mask = cv2.bitwise_or(red_mask1,red_mask2)

# 提取红色区域
red_result = cv2.bitwise_and(img,img,mask=red_mask)

# ==============================
# 7. H 阈值调整实验
# ==============================

lower_blue_narrow = np.array([105,80,50])
upper_blue_narrow = np.array([115,255,255])

blue_mask_narrow = cv2.inRange(
    hsv,
    lower_blue_narrow,
    upper_blue_narrow
)

# ==============================
# 8. S 阈值调整实验
# ==============================

lower_blue_s = np.array([90,180,50])
upper_blue_s = np.array([130,255,255])

blue_mask_s = cv2.inRange(
    hsv,
    lower_blue_s,
    upper_blue_s
)

# ==============================
# 9. V 阈值调整实验
# ==============================

lower_blue_v = np.array([90,80,150])
upper_blue_v = np.array([130,255,255])

blue_mask_v = cv2.inRange(
    hsv,
    lower_blue_v,
    upper_blue_v
)

# ==============================
# 10. 保存实验结果
# ==============================

results = {
    "blue_mask.jpg": blue_mask,
    "red_mask.jpg": red_mask,
    "blue_result.jpg": blue_result,
    "red_result.jpg": red_result,
    "blue_mask_narrow.jpg": blue_mask_narrow,
    "blue_mask_s.jpg": blue_mask_s,
    "blue_mask_v.jpg": blue_mask_v
}

for name,result in results.items():
    success = cv2.imwrite(os.path.join(OUTPUT_DIR, name),result)
    print(name,"保存成功:",success)

# ==============================
# 11. 输出信息
# ==============================

print("Blue mask shape:",blue_mask.shape)
print("Red mask shape:",red_mask.shape)

print("Blue mask dtype:",blue_mask.dtype)
print("Red mask dtype:",red_mask.dtype)

print("Mask pixel:",blue_mask[100,100])
print("Original pixel:",img[100,100])
print("Blue result pixel:",blue_result[100,100])

# ==============================
# 12. 显示实验结果
# ==============================

cv2.imshow("Original",img)

cv2.imshow("Blue Mask",blue_mask)
cv2.imshow("Blue Result",blue_result)

cv2.imshow("Red Mask",red_mask)
cv2.imshow("Red Result",red_result)

cv2.imshow("Blue H Narrow",blue_mask_narrow)
cv2.imshow("Blue High S",blue_mask_s)
cv2.imshow("Blue High V",blue_mask_v)

cv2.waitKey(0)
cv2.destroyAllWindows()

print("HSV 颜色分割实验完成！")
