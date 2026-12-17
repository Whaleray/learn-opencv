"""Render reproducible distorted chessboards with a known simulated camera."""

from pathlib import Path

import cv2
import numpy as np

from camera_calibration import PATTERN_SIZE, SYNTHETIC_IMAGES


IMAGE_SIZE = (1280, 960)
SQUARE_MM = 25.0
K = np.array([[1020.0, 0, 630.0], [0, 1010.0, 474.0], [0, 0, 1]])
DIST = np.array([-0.19, 0.055, 0.001, -0.0008, 0.0])
# Euler angles in degrees (x, y, z), then board-centre translation in mm.
POSES = (
    ((11, -12, -14), (-22, -40, 545)),
    ((-25, 17, 10), (98, -52, 500)),
    ((21, 23, -9), (-105, 58, 530)),
    ((-18, -28, 19), (92, 52, 505)),
    ((31, -8, 8), (-22, -102, 445)),
    ((-29, -11, -16), (4, 88, 445)),
    ((7, 32, 24), (-119, -53, 465)),
    ((15, -34, -23), (121, -8, 455)),
    ((-10, 23, 35), (-48, 43, 400)),
    ((-32, 9, -28), (32, -29, 430)),
)


def board_texture(pixels_per_cell):
    cols, rows = (n + 1 for n in PATTERN_SIZE)
    texture = np.full(((rows + 2) * pixels_per_cell, (cols + 2) * pixels_per_cell), 246, np.uint8)
    for row in range(rows):
        for col in range(cols):
            y = (row + 1) * pixels_per_cell
            x = (col + 1) * pixels_per_cell
            shade = 18 if (row + col) % 2 == 0 else 246
            texture[y:y + pixels_per_cell, x:x + pixels_per_cell] = shade
    return texture


def ideal_pixel_grid(scale):
    width, height = IMAGE_SIZE
    xs = (np.arange(width * scale, dtype=np.float32) + 0.5) / scale - 0.5
    ys = (np.arange(height * scale, dtype=np.float32) + 0.5) / scale - 0.5
    grid = np.stack(np.meshgrid(xs, ys), axis=-1)
    # For each distorted destination pixel, find its location in the ideal image.
    ideal = cv2.undistortPoints(grid.reshape(-1, 1, 2), K, DIST, P=K)
    return ideal.reshape(height * scale, width * scale, 2)


def render_board(texture, ideal, angles, translation, pixels_per_cell, scale):
    rx, ry, rz = [
        cv2.Rodrigues(axis * angle)[0]
        for axis, angle in zip(np.eye(3), np.radians(angles))
    ]
    rotation = rz @ ry @ rx
    plane_to_ideal = K @ np.column_stack((rotation[:, :2], translation))
    # The board origin sits at the texture centre.
    step = SQUARE_MM / pixels_per_cell
    tex_height, tex_width = texture.shape
    texture_to_plane = np.array(
        [[step, 0, -(tex_width - 1) * step / 2],
         [0, step, -(tex_height - 1) * step / 2],
         [0, 0, 1]]
    )
    ideal_to_texture = np.linalg.inv(plane_to_ideal @ texture_to_plane)
    sample_map = cv2.perspectiveTransform(ideal, ideal_to_texture)
    oversampled = cv2.remap(texture, sample_map, None, cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=155)
    return cv2.resize(oversampled, IMAGE_SIZE, interpolation=cv2.INTER_AREA)


def main():
    # Refuse collisions, even when an existing file was supplied by the user.
    targets = [SYNTHETIC_IMAGES / f"synthetic_{index:02}.png"
               for index in range(1, len(POSES) + 1)]
    existing = [path for path in targets if path.exists()]
    if existing:
        raise SystemExit(f"合成图目标已存在，生成已停止：{existing[0]}")
    SYNTHETIC_IMAGES.mkdir(parents=True, exist_ok=True)
    pixels_per_cell = 80
    scale = 2
    texture = board_texture(pixels_per_cell)
    ideal = ideal_pixel_grid(scale)
    for index, (path, (angles, translation)) in enumerate(zip(targets, POSES), 1):
        image = render_board(texture, ideal, angles, translation, pixels_per_cell, scale)
        cv2.putText(image, f"SYNTHETIC | Calib | {index:02}", (22, 930),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, 30, 2, cv2.LINE_AA)
        ok, data = cv2.imencode(".png", image)
        if not ok:
            raise OSError(f"无法编码图像 {path}")
        with path.open("xb") as stream:
            stream.write(data.tobytes())
        print(path.relative_to(Path(__file__).resolve().parent))


if __name__ == "__main__":
    main()

