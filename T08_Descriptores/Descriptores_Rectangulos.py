import cv2
import numpy as np

img =cv2.imread("D:/Universidad/Clases_2025/PDI/Descriptores/lechuga.jpg")
img=cv2.blur(img,(5,5))
lista_areas=[]

#Binarizar la imagen
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV, cv2.THRESH_OTSU)

#encontrar los contornos 
contornos, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(img, contornos, -1, (0,255,0), 2)

#encontrar el contorno mas grande
list_areas=[]
for i in range(len(contornos)):
    area=cv2.contourArea(contornos[i])
    list_areas.append(area)
contornoMAX = list_areas.index(max(list_areas))
print(contornoMAX)

#ajustar un circulo
(x,y),radio=cv2.minEnclosingCircle(contornos[contornoMAX])
centro=(int(x),int(y))
radio = int(radio)
cv2.circle(img,centro,radio,(40,140,255),2)

#ajustar un rectangulo inclinado
rectangulo = cv2.minAreaRect(contornos[contornoMAX])
box = cv2.boxPoints(rectangulo)
box = np.int32(box)
cv2.drawContours(img,[box],0,(0,0,255),2)

#Ajustar un rectangulo
x,y,w,h=cv2.boundingRect(contornos[contornoMAX])
cv2.rectangle(img,(x,y),(x+w,y+h),(0,0,255),2)
#print(x,y,w,h)
#cv2.rectangle(img,(x,y),(x+w,y+h),(0,0,255),2)

#mostrar resultados
cv2.imshow("Ajustar", img)
cv2.waitKey(0)
cv2.destroyAllWindows()