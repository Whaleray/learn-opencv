import cv2
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 1. 读取图片
image = cv2.imread(os.path.join(BASE_DIR, "images", "chessboard.jpg"))

if image is None:
    print("图片读取失败")
    exit()

print("图片尺寸:",image.shape)

# 2. 转换为灰度图
gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)

print("Gray shape:",gray.shape)
print("Gray dtype:",gray.dtype)

# 3. 设置棋盘格内角点数量
pattern_size = (9,6)

# 4. 检测角点
ret,corners = cv2.findChessboardCornersSB(
    gray,
    pattern_size
)

print("是否检测成功:",ret)

if ret:
    print("角点数量:",len(corners))
    print("角点数据形状:",corners.shape)

# 5. 绘制角点
if ret:
    cv2.drawChessboardCorners(
        image,
        pattern_size,
        corners,
        ret
    )

    os.makedirs(OUTPUT_DIR,exist_ok=True)

    cv2.imwrite(os.path.join(OUTPUT_DIR, "corners.jpg"),image)

    cv2.imshow("Chessboard Corners",image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

# 构造棋盘格三维坐标
objp = np.zeros((54,3),np.float32)

objp[:,:2] = np.mgrid[0:9,0:6].T.reshape(-1,2)

square_size = 25

objp[:,:2] *= square_size

print("Object points shape:",objp.shape)
print("Object points dtype:",objp.dtype)
print("前五个三维点:")
print(objp[:5])