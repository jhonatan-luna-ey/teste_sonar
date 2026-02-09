import easyocr
import numpy
import os
import cv2
from PIL import Image, ImageDraw, ImageFont

"""
De acordo com esse teste, a cor vermelha clara na Categoria de Habilitação atrapalha a leitura do 
EasyOCR. Na outra imagem na qual eu substitui a cor para preto no Gimp naquela região, fez com que
reconhecesse facilmente a categoria de habilitação. 

"""

def draw_boxes(image, bounds, color='yellow', width=2):
    draw = ImageDraw.Draw(image)
    for bound in bounds:
        p0, p1, p2, p3 = bound[0]
        draw.line([*p0, *p1, *p2, *p3, *p0], fill=color, width=width)
    return image

path_image = os.getenv("IMAGE_PATH", "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//outros")
reader = easyocr.Reader(["pt"])

pictures = [file for file in os.listdir(path_image) if file.endswith((".jpeg", ".jpg", ".png"))]
i = 1
for picture in pictures:
    path = os.path.join(path_image, picture)

    # Desenha a borda da imagem
    im = Image.open(path)
    border = reader.readtext(path, detail=1, paragraph=False)
    draw_boxes(im, border)

    result = reader.readtext(path, detail=0, paragraph=False)
    print(f"Leitura da imagem {i}:\n{result}")
    i += 1