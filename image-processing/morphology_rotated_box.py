
import cv2
import numpy as np
import os

def load_image(path,mode=cv2.IMREAD_COLOR):
    img = cv2.imread(path,mode)

    if img is None:
        print("图片读取失败:",path)
        return None

    print("图片读取成功:",path)
    print("图片尺寸:",img.shape)

    return img

def save_image(path,img):
    success = cv2.imwrite(path,img)
    print(path,"保存成功:",success)
    return success

def find_contours(img):
    contours,hierarchy = cv2.findContours(
        img,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    return contours,hierarchy

def filter_contours(contours,min_area,min_ratio):
    filtered = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if area < min_area:
            continue

        rect = cv2.minAreaRect(contour)
        center,size,angle = rect

        w,h = size

        if min(w,h) == 0:
            continue

        ratio = max(w,h)/min(w,h)

        if ratio >= min_ratio:
            filtered.append(contour)

    return filtered

def draw_contours(img,contours):
    result = img.copy()

    cv2.drawContours(
        result,
        contours,
        -1,
        (0,255,0),
        2
    )

    return result

def draw_rotated_boxes(img,contours):
    result = img.copy()

    for i,contour in enumerate(contours):
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour,True)

        rect = cv2.minAreaRect(contour)
        center,size,angle = rect

        w,h = size
        ratio = max(w,h)/min(w,h)

        box = cv2.boxPoints(rect)
        box = np.int32(box)

        cv2.drawContours(
            result,
            [box],
            0,
            (0,255,0),
            2
        )

        print("\n候选目标:",i)
        print("面积:",area)
        print("周长:",perimeter)
        print("中心坐标:",center)
        print("矩形尺寸:",size)
        print("旋转角度:",angle)
        print("长宽比:",ratio)

    return result

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir,exist_ok=True)

    # 1. 读取图片
    mask = load_image(
        os.path.join(base_dir, "images", "blue_mask.jpg"),
        cv2.IMREAD_GRAYSCALE
    )

    original = load_image(os.path.join(base_dir, "images", "test.jpg"))

    if mask is None or original is None:
        raise SystemExit

    # 2. 反转Mask
    object_mask = cv2.bitwise_not(mask)

    # 3. 形态学处理
    kernel = np.ones((3,3),np.uint8)

    opened = cv2.morphologyEx(
        object_mask,
        cv2.MORPH_OPEN,
        kernel
    )

    # 4. 提取轮廓
    contours,hierarchy = find_contours(opened)

    print("\n原始轮廓数量:",len(contours))

    # 5. 面积和长宽比筛选
    filtered = filter_contours(
        contours,
        500,
        2.0
    )

    print("筛选后轮廓数量:",len(filtered))

    # 6. 绘制轮廓
    contour_image = draw_contours(
        original,
        filtered
    )

    # 7. 绘制最小外接旋转矩形
    candidate_image = draw_rotated_boxes(
        original,
        filtered
    )

    # 8. 保存结果
    save_image(
        os.path.join(output_dir, "contours.jpg"),
        contour_image
    )

    save_image(
        os.path.join(output_dir, "candidate_lights.jpg"),
        candidate_image
    )

    # 9. 显示结果
    cv2.imshow("Original",original)
    cv2.imshow("Object Mask",object_mask)
    cv2.imshow("Opened",opened)
    cv2.imshow("Contours",contour_image)
    cv2.imshow("Candidate Lights",candidate_image)

    cv2.waitKey(0)
    cv2.destroyAllWindows()

    print("\n形态学滤波与旋转矩形筛选完成！")

if __name__ == "__main__":
    main()
