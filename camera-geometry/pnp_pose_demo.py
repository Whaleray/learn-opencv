"""用一本书演示 PnP：投影、反求位姿、检查误差。"""

import cv2
import numpy as np


# 书宽 20 cm、高 10 cm。封面中心为原点，向右和向下为正。
# 顺序固定为 A 左上、B 右上、C 右下、D 左下。
object_points = np.array([
    [-10, -5, 0],
    [10, -5, 0],
    [10, 5, 0],
    [-10, 5, 0],
], dtype=np.float64)

K = np.array([
    [600, 0, 320],
    [0, 600, 240],
    [0, 0, 1],
], dtype=np.float64)
dist_coeffs = None  # 模拟镜头无畸变。


def estimate_pose(image_points, label):
    # 第 i 个像素必须对应 object_points 的第 i 个角。
    ok, rvec, tvec = cv2.solvePnP(
        object_points, image_points, K, dist_coeffs
    )
    if not ok:
        raise RuntimeError("solvePnP 未能求出位姿")

    # 用求出的位姿再投影一次，逐个比较角点。
    projected, _ = cv2.projectPoints(
        object_points, rvec, tvec, K, dist_coeffs
    )
    projected = projected.reshape(-1, 2)
    errors = np.linalg.norm(projected - image_points, axis=1)

    # 从旋转矩阵取出封面法线与相机 Z 轴的夹角。
    # 正对镜头时为 0°。绕镜头 Z 轴转动不会改变这个夹角。
    rotation_matrix, _ = cv2.Rodrigues(rvec)
    tilt_deg = np.degrees(np.arccos(np.clip(rotation_matrix[2, 2], -1, 1)))

    print(f"\n{label}")
    print("rvec:", rvec.ravel())
    print("tvec (cm):", tvec.ravel())
    print(f"封面倾斜角: {tilt_deg:.3f}°")
    for name, observed, predicted, error in zip(
        "ABCD", image_points, projected, errors
    ):
        print(f"  {name}: 输入 {observed}  重投影 {predicted}  误差 {error:.3f} px")


def main():
    np.set_printoptions(precision=3, suppress=True)
    rvec_true = np.zeros((3, 1), dtype=np.float64)  # 封面正对镜头。

    for depth_cm in (30.0, 120.0):
        tvec_true = np.array([[0.0], [0.0], [depth_cm]])

        # 正向：用已知位姿生成模拟照片上的角点。
        image_points, _ = cv2.projectPoints(
            object_points, rvec_true, tvec_true, K, dist_coeffs
        )
        image_points = image_points.reshape(-1, 2)

        # 反向：只向求解函数提供角点，不提供真实位姿。
        print(f"\n真实深度: {depth_cm:.0f} cm")
        estimate_pose(image_points, "原始角点")

        # B 是第二行，下标为 1。只把横坐标向右移 1 px。
        perturbed_points = image_points.copy()
        perturbed_points[1, 0] += 1.0
        estimate_pose(perturbed_points, "B 角向右偏 1 px")


if __name__ == "__main__":
    main()