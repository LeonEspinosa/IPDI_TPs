import imageio
import numpy as np
import matplotlib.pyplot as plt
img = imageio.imread("./boca.jpg")
# Saber informacion
print(img.shape,img.dtype)
# Convertir la imagen en un array y la normalizamos
img = np.clip(img/255.,0.,1.)

# Creamos la transformacion linelgi de img -> YIQ

yiq = np.zeros(img.shape)
yiq[:,:,0] = 0.229*img[:,:,0] + 0.587*img[:,:,1] + 0.114*img[:,:,2]
yiq[:,:,1] = 0.595716*img[:,:,0] - 0.274453*img[:,:,1] - 0.321263*img[:,:,2]
yiq[:,:,2] = 0.211456*img[:,:,0] - 0.522591*img[:,:,1] + 0.311135*img[:,:,2]
# Chequear que Y’ <git add README.md= 1
if np.any(yiq[:, :, 0] > 1):
    print("Advertencia: Valores de Y' mayores que 1 detectados. Se recortarán a 1.")
    yiq[:, :, 0] = np.clip(yiq[:, :, 0], 0, 1)

# Chequear -0.5957 < I’ < 0.5957
if np.any(yiq[:, :, 1] < -0.5957) or np.any(yiq[:, :, 1] > 0.5957):
    print("Advertencia: Valores de I' fuera del rango [-0.5957, 0.5957] detectados. Se recortarán al rango.")
    yiq[:, :, 1] = np.clip(yiq[:, :, 1], -0.5957, 0.5957)

# Chequear -0.5226 < Q’ < 0.5226
if np.any(yiq[:, :, 2] < -0.5226) or np.any(yiq[:, :, 2] > 0.5226):
    print("Advertencia: Valores de Q' fuera del rango [-0.5226, 0.5226] detectados. Se recortarán al rango.")
    yiq[:, :, 2] = np.clip(yiq[:, :, 2], -0.5226, 0.5226)
# Convertir de YIQ -> RGB
rgb = np.zeros(yiq.shape)
rgb[:,:,0] = yiq[:,:,0] + 0.9663*yiq[:,:,1] + 0.6210*yiq[:,:,2]
rgb[:,:,1] = yiq[:,:,0] - 0.2721*yiq[:,:,1] - 0.6474*yiq[:,:,2]
rgb[:,:,2] = yiq[:,:,0] - 1.1070*yiq[:,:,1] + 1.7046*yiq[:,:,2]
# Convertir el RGB en pixeles
rgb_bytes = (rgb*255).astype(np.uint8)
# Graficar un píxel
pixel_x, pixel_y = 50, 100
pixel_rgb = rgb_bytes[pixel_y, pixel_x]
print(f"Valor del píxel en ({pixel_x}, {pixel_y}): RGB = {pixel_rgb}")
plt.figure(figsize=(2, 2))
plt.imshow(np.array([[pixel_rgb]]))

plt.show()
# Graficar los canales YIQ y la imagen original 
titles = ['Imagen Original', 'Y (Luminancia)', 'I (Crominancia)', 'Q (Color)']
plt.figure(figsize=(16, 4))
plt.subplot(1, 4, 1)
plt.imshow(img)
plt.title(titles[0])
plt.axis('off')

for i in range(3):
    plt.subplot(1, 4, i+2)
    plt.imshow(yiq[:, :, i], 'gray', vmin=np.min(yiq[:, :, i]), vmax=np.max(yiq[:, :, i]))
    plt.title(titles[i+1])
    plt.axis('off')
plt.show()

