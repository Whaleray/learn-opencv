
import cv2
import numpy as np
import os
import math

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH = os.path.join(BASE_DIR,"images","test.jpg")
OUTPUT_DIR = os.path.join(BASE_DIR,"output")

def load_image(path):
    img = cv2.imread(path)

    if img is None:
        print("图片读取失败:",path)
        return None

    print("图片读取成功:",img.shape)
    return img

def save_image(path,img):
    success = cv2.imwrite(path,img)
    print(path,"保存成功:",success)

def get_light_info(contour):
    rect = cv2.minAreaRect(contour)
    center,size,angle = rect

    w,h = size
    length = max(w,h)
    width = min(w,h)

    if width == 0:
        return None

    ratio = length/width

    box = cv2.boxPoints(rect)
    box = np.array(box,dtype=np.float32)

    # 根据四条边计算长轴方向
    edges = []
    for i in range(4):
        p1 = box[i]
        p2 = box[(i+1)%4]
        vector = p2-p1
        length_edge = np.linalg.norm(vector)
        edges.append((length_edge,vector))

    vector = max(edges,key=lambda x:x[0])[1]

    angle = math.degrees(
        math.atan2(vector[1],vector[0])
    )

    # 统一为无方向直线角度
    angle = (angle+90)%180-90

    return {
        "center":center,
        "length":length,
        "width":width,
        "ratio":ratio,
        "angle":angle,
        "box":box,
        "contour":contour
    }

def detect_lights(img):
    hsv = cv2.cvtColor(img,cv2.COLOR_BGR2HSV)

    lower_blue = np.array([85,70,100])
    upper_blue = np.array([125,255,255])

    mask = cv2.inRange(
        hsv,
        lower_blue,
        upper_blue
    )

    kernel = np.ones((3,3),np.uint8)

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    contours,_ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    lights = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if area < 150 or area > 20000:
            continue

        light = get_light_info(contour)

        if light is None:
            continue

        if light["ratio"] < 2.5:
            continue

        lights.append(light)

    print("\n原始轮廓数量:",len(contours))
    print("候选灯条数量:",len(lights))

    return mask,lights

def angle_difference(a,b):
    diff = abs(a-b)
    return min(diff,180-diff)

def match_lights(lights):
    armor_candidates = []

    for i in range(len(lights)):
        for j in range(i+1,len(lights)):

            left = lights[i]
            right = lights[j]

            # 按照中心横坐标排序
            if left["center"][0] > right["center"][0]:
                left,right = right,left

            avg_length = (
                left["length"]+right["length"]
            )/2

            # 1. 长度差
            length_diff = abs(
                left["length"]-right["length"]
            )/avg_length

            if length_diff > 0.35:
                continue

            # 2. 倾斜角差
            angle_diff = angle_difference(
                left["angle"],
                right["angle"]
            )

            if angle_diff > 20:
                continue

            # 3. 中心距离
            dx = right["center"][0]-left["center"][0]
            dy = right["center"][1]-left["center"][1]

            distance = math.sqrt(dx*dx+dy*dy)
            distance_ratio = distance/avg_length

            if distance_ratio < 1.0 or distance_ratio > 5.0:
                continue

            # 4. 中心高度差
            height_diff = abs(
                left["center"][1]-right["center"][1]
            )

            if height_diff/avg_length > 0.6:
                continue

            armor_candidates.append((left,right))

    print("匹配成功的装甲板候选数量:",len(armor_candidates))

    return armor_candidates

def get_armor_corners(left,right):
    def get_top_bottom(box):
        points = sorted(box,key=lambda p:p[1])

        top = sorted(points[:2],key=lambda p:p[0])
        bottom = sorted(points[2:],key=lambda p:p[0])

        return top,bottom

    left_top,left_bottom = get_top_bottom(left["box"])
    right_top,right_bottom = get_top_bottom(right["box"])

    corners = np.array([
        left_top[0],
        right_top[1],
        right_bottom[1],
        left_bottom[0]
    ],dtype=np.float32)

    return corners

def main():
    os.makedirs(OUTPUT_DIR,exist_ok=True)

    img = load_image(IMAGE_PATH)

    if img is None:
        return

    # 1. 提取灯条
    mask,lights = detect_lights(img)

    # 2. 绘制候选灯条
    light_result = img.copy()

    for i,light in enumerate(lights):
        box = np.int32(light["box"])

        cv2.drawContours(
            light_result,
            [box],
            0,
            (0,255,0),
            2
        )

        cv2.putText(
            light_result,
            str(i),
            tuple(np.int32(light["center"])),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0,255,0),
            2
        )

        print("\n灯条:",i)
        print("中心:",light["center"])
        print("长度:",light["length"])
        print("宽度:",light["width"])
        print("长宽比:",light["ratio"])
        print("角度:",light["angle"])

    # 3. 灯条配对
    candidates = match_lights(lights)

    # 4. 绘制装甲板候选
    armor_result = img.copy()

    with open(
        os.path.join(OUTPUT_DIR,"corners.txt"),
        "w",
        encoding="utf-8"
    ) as f:

        for i,(left,right) in enumerate(candidates):

            corners = get_armor_corners(
                left,right
            )

            points = np.int32(corners)

            cv2.polylines(
                armor_result,
                [points],
                True,
                (0,255,0),
                3
            )

            center = np.mean(points,axis=0)

            cv2.putText(
                armor_result,
                "Armor "+str(i),
                tuple(np.int32(center)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,0),
                2
            )

            f.write("Armor "+str(i)+"\n")
            f.write(str(corners.tolist())+"\n\n")

            print("\n装甲板:",i)
            print("四角点:")
            print(corners)

    # 5. 保存图片
    save_image(
        os.path.join(OUTPUT_DIR,"blue_mask.jpg"),
        mask
    )

    save_image(
        os.path.join(OUTPUT_DIR,"candidate_lights.jpg"),
        light_result
    )

    save_image(
        os.path.join(OUTPUT_DIR,"candidate_armor.jpg"),
        armor_result
    )

    # 6. 显示
    cv2.imshow("Blue Mask",mask)
    cv2.imshow("Candidate Lights",light_result)
    cv2.imshow("Candidate Armor",armor_result)

    cv2.waitKey(0)
    cv2.destroyAllWindows()

    print("\n灯条检测与装甲板配对原型运行完成！")

if __name__ == "__main__":
    main()
