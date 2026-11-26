





from importlib import import_module
from pathlib import Path

import cv2
import numpy as np


VIDEO = None
CAMERA_JSON = None
BOARD_MM = (214, 72)
TARGET_COLOR, TARGET_NUMBER = "BLUE", "3"
WINDOW = 10
AHEAD_SECONDS = 0.2

GREEN = (90, 230, 100)
CYAN = (255, 245, 0)
ORANGE = (0, 170, 255)
PURPLE = (235, 130, 235)


# ---------- 视频读取 ----------
def read_frames(capture, first):
    yield first
    while True:
        found, frame = capture.read()
        if not found:
            return
        yield frame


# ---------- 逐帧测量 ----------
def measure(stage1, image, camera, distortion, points):
    matches = []
    for color, number, corners in stage1.detect(image):
        if (color, number) == (TARGET_COLOR, TARGET_NUMBER):
            matches.append(corners)
    if len(matches) != 1:
        return None
    corners = matches[0]
    pose = stage1.solve_pose(corners, camera, distortion, points)
    if pose is None:
        return None
    return corners, pose[1].ravel()


# ---------- 匀速预测 ----------
def predict_position(positions, fps, horizon):
    time = (np.arange(len(positions)) - (len(positions) - 1)) / fps
    speed, current = np.polyfit(time, np.array(positions), 1)
    return current + speed * horizon


# ---------- 逐帧预测与误差对照 ----------
def run_video(stage1, frames, fps, camera, distortion, points, writer, demo):
    ahead_frames = max(1, round(AHEAD_SECONDS * fps))
    horizon = ahead_frames / fps
    positions = []
    forecasts = {}
    errors, baseline_errors = [], []

    for index, image in enumerate(frames):
        observed = measure(stage1, image, camera, distortion, points)
        draw_header(image, index, horizon, demo)
        if observed is None:
            positions.clear()
            forecasts.clear()
            write_text(image, "Target missing or ambiguous", 94, ORANGE)
            writer.write(image)
            continue

        corners, position = observed
        actual = project_center(position, camera, distortion)
        draw_observation(image, corners, position, actual)

        if index in forecasts:
            predicted, baseline = forecasts.pop(index)
            error = np.linalg.norm(predicted - position)
            baseline_error = np.linalg.norm(baseline - position)
            errors.append(error)
            baseline_errors.append(baseline_error)
            draw_comparison(image, actual, predicted, baseline, camera, distortion)
            label = f"From #{index - ahead_frames} to #{index}   CV: {error:.1f} mm   Stay: {baseline_error:.1f} mm"
            write_text(image, label, 94, ORANGE)
        else:
            label = "Forecast saved, waiting for its comparison frame" if len(positions) + 1 >= WINDOW else "Waiting for a continuous track"
            write_text(image, label, 94, ORANGE)

        positions.append(position)
        positions = positions[-WINDOW:]
        if len(positions) == WINDOW:
            predicted = predict_position(positions, fps, horizon)
            future_frame = index + ahead_frames
            forecasts[future_frame] = (predicted, position)
            if predicted[2] > 0:
                future = project_center(predicted, camera, distortion)
                cv2.arrowedLine(image, actual, future, CYAN, 2, tipLength=.28)
            write_text(image, f"New forecast: #{index} -> #{future_frame}", 71, CYAN)
        writer.write(image)

    if errors:
        print(f"预测间隔 {horizon:.3f} 秒，可对照 {len(errors)} 次")
        print(f"匀速模型平均差 {np.mean(errors):.2f} mm")
        print(f"以预测起点位置为基准，平均差 {np.mean(baseline_errors):.2f} mm")
    else:
        print("本次没有可对照的预测。请检查目标编号和连续可见的帧数。")


# ---------- 画面标注 ----------
def project_center(position, camera, distortion):
    zero = np.zeros(3)
    pixels, _ = cv2.projectPoints(position.reshape(1, 3), zero, zero, camera, distortion)
    x, y = np.rint(pixels.ravel()).astype(int)
    return int(x), int(y)


def draw_header(image, index, horizon, demo):
    cv2.rectangle(image, (0, 0), (image.shape[1], 123), (32, 32, 32), -1)
    kind = "SYNTHETIC DEMO" if demo else "RECORDED VIDEO / PnP estimates"
    write_text(image, f"{kind} | Frame #{index} | {horizon:.3f} s ahead", 23, (255, 255, 255))
    legend = "Green: observed   Cyan: new forecast   Orange: old forecast   Purple: stay"
    cv2.putText(image, legend, (12, 115), cv2.FONT_HERSHEY_SIMPLEX, .45, (220, 220, 220), 1)


def draw_observation(image, corners, position, actual):
    pixels = np.rint(corners).astype(np.int32)
    cv2.polylines(image, [pixels], True, GREEN, 2)
    cv2.circle(image, actual, 5, GREEN, -1)
    write_text(image, f"{TARGET_COLOR} {TARGET_NUMBER}  Z {position[2]:.0f} mm", 48, GREEN)


def draw_comparison(image, actual, predicted, baseline, camera, distortion):
    guess = project_center(predicted, camera, distortion)
    stay = project_center(baseline, camera, distortion)
    cv2.line(image, stay, actual, PURPLE, 1)
    cv2.circle(image, stay, 6, PURPLE, 2)
    cv2.drawMarker(image, guess, ORANGE, cv2.MARKER_CROSS, 20, 2)


def write_text(image, text, y, color):
    cv2.putText(image, text, (12, y), cv2.FONT_HERSHEY_SIMPLEX, .52, color, 1)


# ---------- 程序入口 ----------
def main():
    stage1 = import_module("第一阶段_装甲板识别与解算")
    folder = Path(__file__).resolve().parent
    demo = VIDEO is None
    source = folder / "第二阶段_原视频.mp4" if demo else Path(VIDEO)
    output = folder / "第二阶段_预测演示.mp4"
    if source.resolve() == output.resolve():
        raise ValueError("请为输入视频使用另一个文件名。")
    capture = cv2.VideoCapture(str(source))
    writer = None
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
        found, first = capture.read()
        if not found or not np.isfinite(fps) or fps <= 0:
            raise ValueError(f"无法读取视频或帧率：{source}")
        if demo:
            camera, distortion, points = stage1.demo_parameters()
        else:
            if CAMERA_JSON is None:
                raise ValueError("请在文件顶部填写 CAMERA_JSON 和 BOARD_MM。")
            camera, distortion, points = stage1.load_calibration(Path(CAMERA_JSON), BOARD_MM, first)
        height, width = first.shape[:2]
        codec = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(output), codec, fps, (width, height))
        if not writer.isOpened():
            raise RuntimeError(f"无法创建结果视频：{output}")
        frames = read_frames(capture, first)
        run_video(stage1, frames, fps, camera, distortion, points, writer, demo)
    finally:
        capture.release()
        if writer is not None:
            writer.release()
    print(f"结果视频 {output}")


if __name__ == "__main__":
    main()
