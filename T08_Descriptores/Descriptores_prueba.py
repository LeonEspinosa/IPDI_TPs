import cv2
list_areas=[]

img = cv2.imread("D:/Universidad/Clases_2025/PDI/Descriptores/lechuga.jpg")

#Binarizar img
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV, cv2.THRESH_OTSU)

#Encontrar Contornos
contornos, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print(str(len(contornos)) + " Contornos encontrados")

#Contorno mas grande
for i in range(len(contornos)):
    area=cv2.contourArea(contornos[i])
    list_areas.append(area)

contornoMAX = list_areas.index(max(list_areas))
print(str(contornoMAX) + " Contorno mas grande" )
cv2.drawContours(img, contornos, contornoMAX, (255,255,0), 3)


#Hull    
hull = cv2.convexHull(contornos[contornoMAX])

#APROX
epsilon = 0.001*cv2.arcLength(contornos[1], True)
approx = cv2.approxPolyDP(contornos[1], epsilon, True)

#Dibujar Contornos Hull
cv2.putText(img, "Hull", (700,30), cv2.FONT_HERSHEY_PLAIN, 2, (200,50,255), 2)
cv2.drawContours(img, [hull], -1, (200,50,255), 2)
cv2.drawContours(img, hull, -1, (0,0,0), 4)

#Dibujar contornos ApproxPolyDP

cv2.putText(img, "Approx", (100,30), cv2.FONT_HERSHEY_PLAIN, 2, (30,150,255), 2)
cv2.drawContours(img, [approx], -1, (30,150,255), 2)
cv2.drawContours(img, approx, -1, (0,0,0), 4)

#mostrar Resultados
cv2.imshow("Approx - Hull", img)
cv2.waitKey(0)
cv2.destroyAllWindows()