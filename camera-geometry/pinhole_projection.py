
import numpy as np
import cv2
import os

# 1. 图像尺寸
width = 768
height = 512

# 2. 相机参数
fx = 800
fy = 800
cx = width/2
cy = height/2

# 3. 构造内参矩阵
K = np.array([
    [fx,0,cx],
    [0,fy,cy],
    [0,0,1]
],dtype=np.float64)

print("Camera Matrix:")
print(K)

# 4. 构造三维点
points_3d = np.array([
    [0,0,2],
    [0.3,0.2,2],
    [-0.4,-0.2,4],
    [0.5,-0.1,3]
],dtype=np.float64)

# 5. 三维点投影函数
def project_point(point,K):
    X,Y,Z = point

    if Z <= 0:
        return None

    point_3d = np.array([
        [X],
        [Y],
        [Z]
    ])

    projected = K @ point_3d

    u = projected[0,0]/projected[2,0]
    v = projected[1,0]/projected[2,0]

    return np.array([u,v])

# 6. 批量投影
points_2d = []

for point in points_3d:
    projected = project_point(point,K)
    points_2d.append(projected)

points_2d = np.array(points_2d)

print("\n3D Points:")
print(points_3d)

print("\n2D Points:")
print(points_2d)

# 7. 创建画布
img = np.zeros(
    (height,width,3),
    dtype=np.uint8
)

img[:] = 255

# 8. 绘制投影点
for i,point in enumerate(points_2d):

    u = int(point[0])
    v = int(point[1])

    cv2.circle(
        img,
        (u,v),
        6,
        (255,0,0),
        -1
    )

    cv2.putText(
        img,
        f"P{i+1}: ({u},{v})",
        (u+10,v-10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0,0,0),
        1
    )

# 9. 保存图片
base_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(base_dir, "output")
os.makedirs(output_dir,exist_ok=True)

cv2.imwrite(
    os.path.join(output_dir,"projection.png"),
    img
)

print("\nprojection.png 保存成功！")

# 10. 反投影函数
def back_project(pixel,K):
    u,v = pixel

    pixel_point = np.array([
        [u],
        [v],
        [1]
    ],dtype=np.float64)

    K_inv = np.linalg.inv(K)

    ray = K_inv @ pixel_point

    return ray


# 11. 测试反投影
pixel = np.array([504,336])

ray = back_project(pixel,K)

print("\nPixel:")
print(pixel)

print("\nBack Projection Ray:")
print(ray)

# 12. 根据已知深度恢复三维点
depth = 4

point_3d_recovered = ray * depth

print("\nRecovered 3D Point:")
print(point_3d_recovered.flatten())