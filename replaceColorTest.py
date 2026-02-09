from PIL import Image
import numpy as np
import os

path = os.getenv("IMAGE_PATH", "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//cnh//cnh_teste3.jpg")

img = Image.open(path)
img = img.convert("RGB")

pixels = np.array(img)

new_image = []

# item = pixel in rgb Ex: (19,26,55)
# pixels = array of pixels rgb
for item in pixels:
    new_row = []
    for pixel in item:
        # change all red pixels to black
        # pixel[0] = R; pixel[1] = G; pixel[2] = B
        if (pixel[0] in list(range(140, 256))) and (pixel[1] in list(range(0, 140))) and (pixel[2] in list(range(0, 140))):
            new_row.append((0, 0, 0))
        else:
            new_row.append(pixel)
    new_image.append(new_row)

# update image data
img.putdata([tuple(pixel) for row in new_image for pixel in row])

# save new image
output_path = os.getenv("OUTPUT_PATH", "cnh_teste4.jpg")
img.save(output_path)