# import cv2
# import numpy as np
#
# img = cv2.imread("images/test.jpg")
#
# height,width,channel = img.shape

# M = np.float32([[1,0,-80],
#                [0,1,120]])
#
# print(M)
# print(M.dtype)
# print(M.shape)
#
# MA = np.float32([[1,0,150],[0,1,100]])
# MB = np.float32([[1,0,-200],[0,1,-100]])
# MC = np.float32([[1,0,100],[0,1,-150]])
#
# translatedA = cv2.warpAffine(img,MA,(width,height))
# cv2.imwrite("output/translate_A.jpg",translatedA)
# translatedB = cv2.warpAffine(img,MB,(width,height))
# cv2.imwrite("output/translate_B.jpg",translatedB)
# translatedC = cv2.warpAffine(img,MC,(width,height))
# cv2.imwrite("output/translate_C.jpg",translatedC)
#
# translated = cv2.warpAffine(img, M, (width, height))
#
# print("原图 shape:", img.shape)
# print("平移后 shape:", translated.shape)
#
# cv2.imshow("Original", img)
# cv2.imshow("Translated", translated)

# center = (width // 2, height // 2)
#
# print("图片中心坐标:", center)

# center = (width // 2, height // 2)
#
# M = cv2.getRotationMatrix2D(center, -45, 2.0)
#
# print("旋转矩阵：")
# print(M)
# print("矩阵 shape:", M.shape)
#
# rotated = cv2.warpAffine(img,M,(width,height))
#
# cv2.imshow("Original",img)
# cv2.imshow("Rotated 45",rotated)

# flipped = cv2.flip(img,1)
#
# cv2.imshow("Original",img)
# cv2.imshow("Flipped",flipped)

# crop = img[100:300,200:500]
#
# print("裁剪前:",img.shape)
# print("裁剪后:",crop.shape)
#
# cv2.imshow("Crop",crop)
#
# result = cv2.imwrite("output/crop.jpg",crop)
# print("保存成功:",result)
#
# cv2.waitKey(0)
# cv2.destroyAllWindows()


import os
import cv2
import numpy as np

def load_image(path):
    img = cv2.imread(path)

    if(img is None):
        print("图片读取失败!")
        return None

    print("图片读取成功")
    print("图片尺寸：",img.shape)

    return img

def translate_image(img , tx, ty):
    M = np.float32([[1,0,tx],[0,1,ty]])
    translate = cv2.warpAffine(img,M,(img.shape[1],img.shape[0]))
    return translate

def rotate_image(img,angle,scale):
    M = cv2.getRotationMatrix2D((img.shape[1]/2,img.shape[0]/2),angle,scale)
    rotate = cv2.warpAffine(img,M,(img.shape[1],img.shape[0]))
    return rotate

def flip_image(img,mode):
    flipped = cv2.flip(img,mode)
    return flipped

def crop_image(img,x1,y1,x2,y2):
    if (x1<0 or y1<0 or x2>img.shape[1] or y2>img.shape[0]
        or x1>=x2 or y1>=y2):
        return None
    cropped = img[y1:y2,x1:x2]
    return cropped

def save_image(path,img):
    success = cv2.imwrite(path,img)
    return success
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    img = load_image(os.path.join(BASE_DIR, "images", "test.jpg"))
    if img is None:
        raise SystemExit

    # 1. 平移
    translated = translate_image(img,100,80)
    success1 = save_image(os.path.join(OUTPUT_DIR, "translate.jpg"),translated)
    print("平移图片保存成功:",success1)
    # 2. 旋转
    rotated = rotate_image(img,45,1.0)
    success2 = save_image(os.path.join(OUTPUT_DIR, "rotate.jpg"),rotated)
    print("旋转图片保存成功:",success2)
    # 3. 翻转
    flipped = flip_image(img,1)
    success3 = save_image(os.path.join(OUTPUT_DIR, "flip.jpg"),flipped)
    print("翻转图片保存成功:",success3)
    # 4. 裁剪
    cropped = crop_image(img,100,100,400,300)
    if cropped is not None:
        success4 = save_image(os.path.join(OUTPUT_DIR, "crop.jpg"),cropped)
        print("裁剪图片保存成功:", success4)

    print("所有变换执行完成！")

#
# cropped = crop_image(img,100,100,768,512)
#
# if cropped is None:
#     print("裁剪参数错误")
# else:
#     print("裁剪成功:",cropped.shape)
#     cv2.imwrite("output/crop_test.jpg",cropped)
# translated = translate_image(img,150,100)
#
# cv2.imwrite("output/translate_test.jpg",translated)
#
# cv2.imshow("Translated",translated)
if __name__ == "__main__":
    main()