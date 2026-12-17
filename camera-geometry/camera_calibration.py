"""Calibrate a camera from 9 x 6 inner-corner chessboard images."""

import argparse
import math
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
SYNTHETIC_IMAGES = ROOT / "images" / "synthetic"
PATTERN_SIZE = (9, 6)
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}


def chessboard_points(square_mm):
    cols, rows = PATTERN_SIZE
    points = np.zeros((cols * rows, 3), np.float32)
    points[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * square_mm
    return points


def read_image(path):
    # Python handles Unicode Windows paths before OpenCV decodes the bytes.
    data = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)


def save_image(path, image):
    ok, data = cv2.imencode(".png", image)
    if not ok:
        raise OSError(f"无法编码图像 {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.tobytes())


def detect_views(image_dir):
    views = []
    image_size = None
    candidates = sorted(
        p for p in image_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES
    )
    for path in candidates:
        try:
            image = read_image(path)
        except (OSError, cv2.error) as exc:
            print(f"跳过 {path.name}（读取失败） {exc}")
            continue
        if image is None:
            print(f"跳过 {path.name}（无法解码）")
            continue
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        size = (gray.shape[1], gray.shape[0])
        if image_size is not None and size != image_size:
            print(f"跳过 {path.name}（尺寸 {size} 与 {image_size} 不同）")
            continue
        found, corners = cv2.findChessboardCornersSB(
            gray, PATTERN_SIZE, flags=cv2.CALIB_CB_NORMALIZE_IMAGE
        )
        if not found or corners is None or corners.shape not in {(54, 2), (54, 1, 2)}:
            print(f"跳过 {path.name}（未检出完整的 54 个内角点）")
            continue
        image_size = size
        views.append((path, image, corners.reshape(-1, 1, 2)))
        print(f"检出 {path.name}（54 个内角点）")
    if len(views) < 3:
        raise ValueError(f"仅找到 {len(views)} 张同尺寸有效图像，至少需要 3 张不同视角。")
    return views, image_size


def reprojection_rmse(object_points, imgpoints, K, dist, rvecs, tvecs):
    errors = []
    for points, observed, rvec, tvec in zip(object_points, imgpoints, rvecs, tvecs):
        projected, _ = cv2.projectPoints(points, rvec, tvec, K, dist)
        residuals = projected.reshape(-1, 2).astype(np.float64) - observed.reshape(-1, 2)
        errors.append(float(np.sqrt(np.mean(np.sum(residuals**2, axis=1)))))
    return errors


def save_visualizations(out_dir, views, K, dist, data_source):
    for path, image, corners in views:
        name = path.name + ".png"
        annotated = image.copy()
        cv2.drawChessboardCorners(annotated, PATTERN_SIZE, corners, True)
        save_image(out_dir / "corners" / name, annotated)

        corrected = cv2.undistort(image, K, dist)
        comparison = cv2.copyMakeBorder(
            np.hstack((image, corrected)), 42, 0, 0, 0, cv2.BORDER_CONSTANT
        )
        for x, label in ((12, "Original"), (image.shape[1] + 12, "Undistorted")):
            source = "SYNTHETIC" if data_source == "synthetic" else "CAPTURED"
            cv2.putText(comparison, f"{label} | {source}", (x, 29),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)
        save_image(out_dir / "undistort" / name, comparison)


def save_calibration(path, data_source, square_mm, image_size, K, dist, rms,
                     views, errors, rvecs, tvecs):
    flags = cv2.FILE_STORAGE_WRITE | cv2.FILE_STORAGE_MEMORY | cv2.FILE_STORAGE_FORMAT_YAML
    storage = cv2.FileStorage("", flags)
    storage.write("data_source", data_source)
    if data_source == "synthetic":
        storage.write("usage", "Synthetic experiment only; not real camera parameters.")
    storage.write("opencv_version", cv2.__version__)
    storage.write("image_width", image_size[0])
    storage.write("image_height", image_size[1])
    storage.write("inner_corners_cols", PATTERN_SIZE[0])
    storage.write("inner_corners_rows", PATTERN_SIZE[1])
    storage.write("square_size_mm", square_mm)
    storage.write("view_count", len(views))
    storage.write("rms_px", float(rms))
    storage.write("K", K)
    storage.write("dist", dist)
    storage.startWriteStruct("views", cv2.FileNode_SEQ)
    for (image_path, _, _), error, rvec, tvec in zip(views, errors, rvecs, tvecs):
        storage.startWriteStruct("", cv2.FileNode_MAP)
        storage.write("image", image_path.name)
        storage.write("rmse_px", error)
        storage.write("rvec", rvec)
        storage.write("tvec", tvec)
        storage.endWriteStruct()
    storage.endWriteStruct()
    payload = storage.releaseAndGetString()

    # Keep the last valid YAML if the new file cannot be committed.
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        temp_path.write_text(payload, encoding="utf-8")
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, help="图片目录，默认 images/synthetic")
    parser.add_argument("--data-source", choices=("synthetic", "captured"), default="synthetic")
    parser.add_argument("--square-mm", type=float, help="棋盘每格边长（毫米）")
    parser.add_argument("--output", type=Path, help="角点图与去畸变图的输出目录")
    parser.add_argument("--config", type=Path, help="标定 YAML 输出路径")
    args = parser.parse_args()

    image_dir = (args.images or SYNTHETIC_IMAGES).resolve()
    if args.data_source == "captured":
        if args.images is None or args.square_mm is None:
            parser.error("实拍模式需要提供 --images 和实测 --square-mm。")
        if image_dir == SYNTHETIC_IMAGES.resolve() or any(
            path.is_file() and path.name.lower().startswith("synthetic_")
            and path.suffix.lower() in IMAGE_SUFFIXES for path in image_dir.glob("*")
        ):
            parser.error("实拍目录包含本实验的合成图。请使用单独的实拍目录。")

    square_mm = args.square_mm if args.square_mm is not None else 25.0
    if not math.isfinite(square_mm) or square_mm <= 0:
        parser.error("--square-mm 必须是有限正数。")
    out_dir = args.output or (ROOT / "output" / f"calibration_{args.data_source}")
    default_yaml = "camera.yaml" if args.data_source == "synthetic" else "camera_captured.yaml"
    config_path = args.config or (ROOT / "config" / default_yaml)
    if config_path.suffix.lower() not in {".yaml", ".yml"}:
        parser.error("--config 必须使用 .yaml 或 .yml 扩展名。")

    try:
        if args.data_source == "synthetic":
            print("数据来源：合成。结果仅用于模拟实验，不能作为真实摄像头参数。")
        views, image_size = detect_views(image_dir)
        template = chessboard_points(square_mm)
        object_points = [template.copy() for _ in views]
        imgpoints = [corners for _, _, corners in views]
        rms, K, dist, rvecs, tvecs = cv2.calibrateCamera(
            object_points, imgpoints, image_size, None, None
        )
        errors = reprojection_rmse(object_points, imgpoints, K, dist, rvecs, tvecs)
        if not all(np.isfinite(value).all() for value in (rms, K, dist, errors, rvecs, tvecs)):
            raise ValueError("标定出现非有限值，请检查棋盘角点与视角分布。")
        save_visualizations(out_dir, views, K, dist, args.data_source)
        save_calibration(config_path, args.data_source, square_mm, image_size, K, dist,
                         rms, views, errors, rvecs, tvecs)
    except (OSError, ValueError, cv2.error) as exc:
        parser.exit(1, f"标定失败：{exc}\n")

    print(f"有效图片 {len(views)} 张，尺寸 {image_size[0]} × {image_size[1]} px")
    print(f"全局重投影 RMS：{rms:.6f} px")
    for (path, _, _), error in zip(views, errors):
        print(f"  {path.name}: {error:.6f} px")
    print(f"K =\n{K}\ndist = {dist.ravel()}")
    print(f"可视化：{out_dir}\nYAML：{config_path}")


if __name__ == "__main__":
    main()

