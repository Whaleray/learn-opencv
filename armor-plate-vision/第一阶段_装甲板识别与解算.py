









import argparse
from hashlib import sha256
import json
from math import hypot
from pathlib import Path

import cv2
import numpy as np


COLORS = {
    "BLUE": [((82, 20, 92), (148, 255, 255))],
    "RED": [((0, 80, 90), (18, 255, 255)), ((169, 80, 90), (179, 255, 255))],
}


SAMPLE_HASH = "3e2e37c65eea57c7b0c86b0a813b68f61d8fb5a64d9493f93816d2ab66176e55"


# ---------- 输入与参数准备 ----------
def load_input(args):
    if args.demo:
        if args.image or args.camera or args.board_mm:
            raise ValueError("请单独运行 --demo。")
        image, _, _, _ = demo_image()
        print("内置练习图。参考板心 (20, -15, 650) 毫米。")
        return image, None
    image_path = args.image or Path(__file__).with_name("第一阶段_清晰实拍.png")
    return read_image(image_path), image_path


def read_image(path):
    pixels = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if pixels is None:
        raise ValueError(f"无法读取图片：{path}")
    return pixels


def demo_image():
    camera, distortion, points = demo_parameters()
    board = np.zeros((144, 428, 3), dtype=np.uint8)
    board[:] = (24, 24, 24)
    board[:, :22] = board[:, -22:] = (255, 145, 0)
    cv2.putText(board, "3", (171, 107), cv2.FONT_HERSHEY_SIMPLEX, 3.2, (255, 255, 255), 9)
    pixels, _ = cv2.projectPoints(points, np.float64([-.10, .16, .07]), np.float64([20, -15, 650]), camera, distortion)
    texture_corners = np.float32([[0, 0], [427, 0], [427, 143], [0, 143]])
    warp = cv2.getPerspectiveTransform(texture_corners, pixels.reshape(4, 2))
    image = cv2.warpPerspective(board, warp, (960, 540), borderValue=(112, 112, 112))
    return image, camera, distortion, points


def pose_inputs(args, image, image_path):
    if args.demo:
        camera, distortion, points = demo_parameters()
        return camera, distortion, points, False
    if args.camera or args.board_mm:
        camera, distortion, points = load_calibration(args.camera, args.board_mm, image)
        return camera, distortion, points, False
    if sha256(image_path.read_bytes()).hexdigest() == SAMPLE_HASH:
        camera, distortion, points = recorded_reference()
        return camera, distortion, points, True
    return None, None, None, False


def load_calibration(path, board_mm, image):
    if path is None or board_mm is None:
        raise ValueError("图片位姿解算需要同时提供 --camera 和正数的 --board-mm 宽 高。")
    if not np.isfinite(board_mm).all() or min(board_mm) <= 0:
        raise ValueError("--board-mm 的宽和高必须是有效的正数。")
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    if tuple(config["image_size"]) != image.shape[1::-1]:
        raise ValueError("图片的尺寸需要与相机标定尺寸一致。")
    camera = np.float64(config["camera_matrix"])
    distortion = np.float64(config["distortion"])
    if camera.shape != (3, 3) or not np.isfinite(camera).all() or not np.isfinite(distortion).all():
        raise ValueError("相机内参应为有效的 3×3 矩阵，畸变系数应为有限数值。")
    return camera, distortion, board_points(*board_mm)


def demo_parameters():
    camera = np.float64([[850, 0, 480], [0, 850, 270], [0, 0, 1]])
    distortion = np.zeros(5)
    points = board_points(214, 72)
    return camera, distortion, points


def recorded_reference():
    camera = np.float64([[6959.7, 0, 1499.3305], [0, 6968.1, 1321.9645], [0, 0, 1]])
    distortion = np.float64([-.0859, 1.065, -.0011, -.0016, 0])
    points = board_points(136, 54)
    return camera, distortion, points


# ---------- 灯条检测与配对 ----------
def detect(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    templates = digit_templates()
    results = []
    for color, ranges in COLORS.items():
        mask = color_mask(hsv, ranges)
        lights = blue_lights(image, mask) if color == "BLUE" else find_lights(mask)

        candidates = []
        for i in range(len(lights)):
            for j in range(i + 1, len(lights)):
                pair = pair_corners(lights[i], lights[j])
                if pair is None:
                    continue
                corners, cost = pair
                number = read_number(image, corners, templates)
                if number == "?" and cost > .6:
                    continue
                if number == "?":
                    cost += .6
                candidates.append((cost, i, j, corners, number))

        used = set()
        for _, i, j, corners, number in sorted(candidates, key=lambda item: item[0]):
            if i not in used and j not in used:
                results.append((color, number, corners))
                used.update((i, j))
    return results


def color_mask(hsv, ranges):
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for low, high in ranges:
        mask |= cv2.inRange(hsv, low, high)
    return mask


def find_lights(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    lights = []
    for contour in contours:
        rectangle = cv2.minAreaRect(contour)
        center, sides, angle = rectangle
        short, long = sorted(sides)
        if long < 8 or short < 1.2 or long / short < 1.9 or cv2.contourArea(contour) < 10:
            continue
        if sides[0] < sides[1]:
            angle += 90
        angle = (angle + 90) % 180 - 90
        if abs(angle) < 50:
            continue
        box = cv2.boxPoints(rectangle)
        lights.append((center, long, angle, box))
    return sorted(lights, key=lambda light: light[0][0])


def blue_lights(image, mask):
    green = image[:, :, 1]
    red = image[:, :, 2]
    lights = find_lights(mask & cv2.inRange(green, 55, 255))
    brighter_lights = find_lights(mask & cv2.inRange(red, 115, 255))
    for candidate in brighter_lights:
        (x, y), length, _, _ = candidate
        duplicate = False
        for (other_x, other_y), other_length, _, _ in lights:
            distance = hypot(x - other_x, y - other_y)
            if distance <= .32 * max(length, other_length):
                duplicate = True
                break
        if not duplicate:
            lights.append(candidate)
    return sorted(lights, key=lambda light: light[0][0])


def pair_corners(left, right):
    (left_x, left_y), left_length, left_angle, left_box = left
    (right_x, right_y), right_length, right_angle, right_box = right
    average_length = (left_length + right_length) / 2
    angle_gap = abs(left_angle - right_angle)
    angle_gap = min(angle_gap, 180 - angle_gap)
    gap = (right_x - left_x) / average_length
    offset = abs(right_y - left_y) / average_length
    length_gap = abs(left_length - right_length) / average_length
    if length_gap > 0.4 or angle_gap > 20 or offset > 0.6 or not 1.0 <= gap <= 4.5:
        return None

    left_order = sorted(left_box, key=lambda point: point[1])
    right_order = sorted(right_box, key=lambda point: point[1])
    top_left = min(left_order[:2], key=lambda point: point[0])
    top_right = max(right_order[:2], key=lambda point: point[0])
    bottom_right = max(right_order[2:], key=lambda point: point[0])
    bottom_left = min(left_order[2:], key=lambda point: point[0])
    corners = np.float32([top_left, top_right, bottom_right, bottom_left])
    return corners, length_gap + offset + angle_gap / 90


# ---------- 数字识别 ----------
def read_number(image, corners, templates):
    rectangle = np.float32([[0, 50], [213, 50], [213, 121], [0, 121]])
    transform = cv2.getPerspectiveTransform(corners, rectangle)
    patch = cv2.warpPerspective(image, transform, (214, 172))
    gray = cv2.cvtColor(patch[:, 43:171], cv2.COLOR_BGR2GRAY)
    for region in (gray[53:119], gray):
        _, binary = cv2.threshold(region, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        shape = find_digit(binary)
        if shape is not None:
            return match_digit(shape, templates)
    return "?"


def find_digit(binary):
    height, width = binary.shape
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    largest_area = 0
    digit = None
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if x == 0 or y == 0 or x + w == width or y + h == height:
            continue
        if h < height * .22 or abs(x + w / 2 - width / 2) > width * .24:
            continue
        area = cv2.contourArea(contour)
        if area > largest_area:
            shape = digit_shape(binary[y:y + h, x:x + w])
            if shape is not None:
                digit = shape
                largest_area = area
    return digit


def digit_shape(binary):
    points = cv2.findNonZero(binary)
    if points is None:
        return None
    x, y, width, height = cv2.boundingRect(points)
    if height < 12 or not 0.15 <= width / height <= 1.1:
        return None
    scale = min(28 / width, 40 / height)
    w, h = round(width * scale), round(height * scale)
    small = cv2.resize(binary[y:y + height, x:x + width], (w, h), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((44, 32), dtype=np.uint8)
    top, left = (44 - h) // 2, (32 - w) // 2
    canvas[top:top + h, left:left + w] = small
    return canvas


def digit_templates():
    templates = []
    for number in range(10):
        for thickness in (5, 9):
            image = np.zeros((90, 86), dtype=np.uint8)
            cv2.putText(image, str(number), (12, 67), cv2.FONT_HERSHEY_SIMPLEX, 2.55, 255, thickness)
            templates.append((number, digit_shape(image)))
    return templates


def match_digit(shape, templates):
    scores = [0.0] * 10
    for number, template in templates:
        similarity = cv2.matchTemplate(shape, template, cv2.TM_CCOEFF_NORMED)[0, 0]
        scores[number] = max(scores[number], similarity)
    best_score, second_score = sorted(scores, reverse=True)[:2]
    if best_score < .65 or best_score - second_score < .06:
        return "?"
    return str(scores.index(best_score))


# ---------- 相机标定与位姿解算 ----------
def run_calibration(args):
    if args.image or args.camera or args.board_mm or args.demo:
        raise ValueError("做棋盘格标定时，请单独运行 --calibrate。")
    cols, rows, square = args.chessboard
    if (not np.isfinite(args.chessboard).all() or not args.calibrate.is_dir()
            or cols % 1 or rows % 1 or min(cols, rows) < 2 or square <= 0):
        raise ValueError("请提供照片目录和有效的棋盘格列数、行数、方格边长。")
    calibrate(args.calibrate, int(cols), int(rows), square)


def calibrate(folder, cols, rows, square_mm):
    pattern = (cols, rows)
    grid = np.zeros((cols * rows, 3), dtype=np.float32)
    index = 0
    for row in range(rows):
        for col in range(cols):
            grid[index] = (col * square_mm, row * square_mm, 0)
            index += 1
    image_points, object_points = [], []
    size = None
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".bmp"}:
            continue
        gray = cv2.cvtColor(read_image(path), cv2.COLOR_BGR2GRAY)
        found, corners = cv2.findChessboardCornersSB(gray, pattern)
        if found:
            if size is not None and size != gray.shape[::-1]:
                raise ValueError("棋盘格照片的分辨率应一致。")
            size = gray.shape[::-1]
            image_points.append(corners)
            object_points.append(grid)
    if len(image_points) < 5:
        raise ValueError("至少需要 5 张从不同角度拍摄、能完整识别内角点的棋盘格照片。")
    rms, matrix, distortion, _, _ = cv2.calibrateCamera(object_points, image_points, size, None, None)
    output = Path("相机标定.json")
    output.write_text(json.dumps({"camera_matrix": matrix.tolist(), "distortion": distortion.ravel().tolist(),
                                  "image_size": size}, indent=2), encoding="utf-8")
    print(f"已标定 {len(image_points)} 张，平均重投影误差 {rms:.3f} 像素。配置：{output.resolve()}")


def board_points(width, height):
    x, y = width / 2, height / 2
    return np.float32([[-x, -y, 0], [x, -y, 0], [x, y, 0], [-x, y, 0]])


def solve_pose(corners, camera, distortion, points):
    if not cv2.isContourConvex(corners):
        return None
    ok, rotation, position = cv2.solvePnP(points, corners, camera, distortion)
    if not ok or position[2, 0] <= 0:
        return None
    projected, _ = cv2.projectPoints(points, rotation, position, camera, distortion)
    pixel_difference = projected.reshape(4, 2) - corners
    squared_distance = np.sum(pixel_difference ** 2, axis=1)
    error = float(np.sqrt(np.mean(squared_distance)))
    return (rotation, position, error) if error <= 3.0 else None


# ---------- 结果展示 ----------
def show_result(image, camera=None, distortion=None, points=None, reference=False):
    detections = detect(image)
    if not detections:
        print("当前图像未找到符合条件的灯条配对。")
    elif camera is None:
        print("已输出识别结果。提供配套标定和尺寸后可计算实际坐标。")
    else:
        print("相机坐标以相机为原点，X 向右、Y 向下、Z 向前，位置单位为毫米。")
    if reference:
        print("实拍参考位姿：相机配置和灯条尺寸为参考值，结果是估算。")
        cv2.rectangle(image, (8, 8), (326, 40), (24, 24, 24), -1)
        cv2.putText(image, "REFERENCE POSE / ESTIMATE", (16, 31), cv2.FONT_HERSHEY_SIMPLEX,
                    .65, (255, 255, 255), 2, cv2.LINE_AA)

    for color, number, corners in detections:
        pixels = np.rint(corners).astype(np.int32)
        cv2.polylines(image, [pixels], True, (90, 230, 100), 2, cv2.LINE_AA)
        for point in pixels:
            cv2.circle(image, tuple(point), 4, (90, 230, 100), -1, cv2.LINE_AA)
        label = f"{color} {number}"

        if camera is not None:
            pose = solve_pose(corners, camera, distortion, points)
            if pose is not None:
                rotation, position, error = pose
                x, y, z = position.ravel()
                label += f"  X{x:.0f} Y{y:.0f} Z{z:.0f} mm"
                if reference:
                    label += " est."
                cv2.drawFrameAxes(image, camera, distortion, rotation, position, 35, 2)
                print("旋转向量（弧度）", rotation.ravel().round(3), f"重投影误差 {error:.2f} px")
            else:
                print("这块板的位姿未通过检查。")
        print(label, "四角（像素）", corners.astype(float).round(1).tolist())
        anchor = (int(pixels[0, 0]), max(20, int(pixels[0, 1]) - 10))
        cv2.putText(image, label, anchor, cv2.FONT_HERSHEY_SIMPLEX, .6, (90, 230, 100), 2, cv2.LINE_AA)


# ---------- 命令行参数与程序入口 ----------
def make_parser():
    parser = argparse.ArgumentParser(description="从单张图识别装甲板并解算位姿。无参数读取同目录的实拍样图。")
    parser.add_argument("image", nargs="?", type=Path, help="要识别的本地图片")
    parser.add_argument("--demo", action="store_true", help="用带配套虚拟相机的内置练习图验证位姿")
    parser.add_argument("--camera", type=Path, help="本图对应的相机标定 JSON")
    parser.add_argument("--board-mm", nargs=2, type=float, metavar=("宽", "高"), help="灯条外侧四点的实际宽高，单位毫米")
    parser.add_argument("--calibrate", type=Path, help="棋盘格照片目录")
    parser.add_argument("--chessboard", nargs=3, type=float, default=[9, 6, 25], metavar=("列", "行", "格长mm"))
    return parser


def main():
    parser = make_parser()
    args = parser.parse_args()
    try:
        if args.calibrate:
            run_calibration(args)
            return
        image, image_path = load_input(args)
        camera, distortion, points, reference = pose_inputs(args, image, image_path)
        output = Path("第一阶段_标注结果.png")
        if image_path and image_path.resolve() == output.resolve():
            raise ValueError("请把输入图片改成与输出文件不同的名称。")
        show_result(image, camera, distortion, points, reference)
        _, png = cv2.imencode(".png", image)
        output.write_bytes(png.tobytes())
        print(f"标注图：{output.resolve()}")
    except (OSError, ValueError, KeyError, cv2.error) as error:
        parser.exit(1, f"处理失败：{error}\n")


if __name__ == "__main__":
    main()
