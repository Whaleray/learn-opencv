
import cv2
import numpy as np

# 1. 读取图片
img = cv2.imread("images/test.jpg")

if img is None:
    print("图片读取失败！")
    exit()

# 2. BGR 转 HSV
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# 3. 输出图像信息
print("BGR shape:", img.shape)
print("HSV shape:", hsv.shape)

print("BGR dtype:", img.dtype)
print("HSV dtype:", hsv.dtype)

# 4. 获取指定位置的像素
print("BGR pixel:", img[100, 100])
print("HSV pixel:", hsv[100, 100])

# 设置蓝色阈值
lower_blue = np.array([90, 80, 50])
upper_blue = np.array([130, 255, 255])

lower_blue_s = np.array([90, 180, 50])
upper_blue_s = np.array([130, 255, 255])

blue_mask_s = cv2.inRange(hsv, lower_blue_s, upper_blue_s)

lower_blue_v = np.array([90, 80, 150])
upper_blue_v = np.array([130, 255, 255])

blue_mask_v = cv2.inRange(hsv, lower_blue_v, upper_blue_v)


lower_blue_narrow = np.array([105, 80, 50])
upper_blue_narrow = np.array([115, 255, 255])

blue_mask_narrow = cv2.inRange(
    hsv,
    lower_blue_narrow,
    upper_blue_narrow
)




# 生成蓝色掩膜
blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

cv2.imshow("Original Mask", blue_mask)
cv2.imshow("High Saturation", blue_mask_s)
cv2.imshow("High Brightness", blue_mask_v)

cv2.waitKey(0)
cv2.destroyAllWindows()




cv2.imshow("Blue Mask Original", blue_mask)
cv2.imshow("Blue Mask Narrow", blue_mask_narrow)

cv2.waitKey(0)
cv2.destroyAllWindows()


# 输出掩膜信息
print("Blue mask shape:", blue_mask.shape)
print("Blue mask dtype:", blue_mask.dtype)

cv2.imshow("Original", img)
cv2.imshow("Blue Mask", blue_mask)

cv2.imwrite("output/blue_mask.jpg", blue_mask)

# 提取原图中的蓝色区域
blue_result = cv2.bitwise_and(img, img, mask=blue_mask)

# 显示结果
cv2.imshow("Original", img)
cv2.imshow("Blue Mask", blue_mask)
cv2.imshow("Blue Result", blue_result)

# 保存结果
cv2.imwrite("output/blue_result.jpg", blue_result)

print("Mask shape:",blue_mask.shape)
print("Result shape:",blue_result.shape)

print("Mask pixel:",blue_mask[100,100])
print("Result pixel:",blue_result[100,100])
print("Original pixel:",img[100,100])

cv2.waitKey(0)
cv2.destroyAllWindows()

# # 红色阈值
# lower_red1 = np.array([0,80,50])
# upper_red1 = np.array([10,255,255])
#
# lower_red2 = np.array([170,80,50])
# upper_red2 = np.array([179,255,255])
#
# # 分别生成两个红色掩膜
# red_mask1 = cv2.inRange(hsv,lower_red1,upper_red1)
# red_mask2 = cv2.inRange(hsv,lower_red2,upper_red2)
#
# # 合并两个掩膜
# red_mask = cv2.bitwise_or(red_mask1,red_mask2)
#
# # 提取原图红色区域
# red_result = cv2.bitwise_and(img,img,mask=red_mask)
#
# # 保存
# cv2.imwrite("output/red_mask.jpg",red_mask)
#
# print("Red mask shape:",red_mask.shape)
# print("Red mask dtype:",red_mask.dtype)