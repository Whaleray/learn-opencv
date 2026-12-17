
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
    return cv2.imwrite(path,img)

def find_contours(img):
    contours,hierarchy = cv2.findContours(
        img,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    return contours,hierarchy

def filter_contours(contours,min_area,min_ratio,max_ratio):
    filtered_contours = []

    for contour in contours:
        area = cv2.contourArea(contour)

        x,y,w,h = cv2.boundingRect(contour)

        if h == 0:
            continue

        ratio = w / h

        if area >= min_area and min_ratio <= ratio <= max_ratio:
            filtered_contours.append(contour)

    return filtered_contours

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

def draw_boxes(img,contours):
    result = img.copy()

    for i,contour in enumerate(contours):
        x,y,w,h = cv2.boundingRect(contour)

        cv2.rectangle(
            result,
            (x,y),
            (x+w,y+h),
            (0,255,0),
            2
        )

        print("目标:",i)
        print("位置:",x,y)
        print("宽度:",w)
        print("高度:",h)
        print("宽高比:",w/h)
        print("面积:",cv2.contourArea(contour))

    return result

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir,exist_ok=True)

    # 1. 读取图片
    mask = load_image(os.path.join(base_dir, "images", "blue_mask.jpg"),cv2.IMREAD_GRAYSCALE)
    original = load_image(os.path.join(base_dir, "images", "test.jpg"))

    if mask is None or original is None:
        raise SystemExit

    # 2. 反转 Mask
    object_mask = cv2.bitwise_not(mask)

    # 3. 统计白色像素
    white_pixels = cv2.countNonZero(object_mask)
    total_pixels = object_mask.size

    print("白色像素数量:",white_pixels)
    print("白色像素占比:",white_pixels/total_pixels)

    save_image(os.path.join(output_dir, "object_mask.jpg"),object_mask)

    # 4. 查找轮廓
    contours,hierarchy = find_contours(object_mask)

    print("检测到的轮廓数量:",len(contours))

    # 5. 输出面积最大的10个轮廓
    sorted_contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    for i,contour in enumerate(sorted_contours[:10]):
        print(
            "轮廓:",i,
            "面积:",cv2.contourArea(contour),
            "坐标点数量:",len(contour)
        )

    # 6. 面积和宽高比筛选
    filtered_contours = filter_contours(
        contours,
        500,
        2,
        3
    )

    print("原始轮廓数量:",len(contours))
    print("筛选后轮廓数量:",len(filtered_contours))

    # 7. 绘制轮廓
    contour_image = draw_contours(
        original,
        filtered_contours
    )

    save_image(os.path.join(output_dir, "contours.jpg"),contour_image)

    # 8. 绘制外接矩形
    box_image = draw_boxes(
        original,
        filtered_contours
    )

    save_image(os.path.join(output_dir, "bounding_boxes.jpg"),box_image)

    # 9. 显示结果
    cv2.imshow("Original",original)
    cv2.imshow("Object Mask",object_mask)
    cv2.imshow("Contours",contour_image)
    cv2.imshow("Bounding Boxes",box_image)

    cv2.waitKey(0)
    cv2.destroyAllWindows()

    print("轮廓提取与几何筛选完成！")

if __name__ == "__main__":
    main()
