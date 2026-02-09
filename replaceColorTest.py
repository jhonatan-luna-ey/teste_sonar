from PIL import Image
import numpy as np
import os

IMAGE_PATH = os.getenv("IMAGE_PATH", "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//cnh//cnh_teste3.jpg")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", "cnh_teste4.jpg")

# Define constants for color ranges
RED_LOWER = 140
RED_UPPER = 256
GREEN_UPPER = 140
BLUE_UPPER = 140

img = Image.open(IMAGE_PATH)
img = img.convert("RGB")

pixels = np.array(img)

# Use NumPy for efficient array manipulations
mask = (pixels[:, :, 0] >= RED_LOWER) & (pixels[:, :, 0] < RED_UPPER) & \
       (pixels[:, :, 1] < GREEN_UPPER) & (pixels[:, :, 2] < BLUE_UPPER)

pixels[mask] = [0, 0, 0]

# Update image with new pixel data
img = Image.fromarray(pixels)
img.save(OUTPUT_PATH)