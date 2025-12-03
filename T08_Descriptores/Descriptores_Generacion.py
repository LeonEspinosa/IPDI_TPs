import cv2
import numpy as np
import logging
from typing import Dict, Any, Tuple, Optional, List

# Configuración de Logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger('IPDI_Descriptores')

class ShapeAnalysisEngine:
    """
    Motor de análisis de descriptores de forma para visión por computadora.
    Integra extracción de contornos, geometría computacional y cálculo de 
    factores de forma invariantes (escalares).
    """

    def __init__(self):
        self.results = {}

    def calculate_geometric_descriptors(self, contour: np.ndarray) -> Dict[str, Any]:
        """
        Calcula un vector de características completo para un contorno dado.
        Incluye medidas métricas, factores de forma y aproximaciones geométricas.
        """
        if contour is None or len(contour) < 5:
            logger.warning("Contorno insuficiente para análisis geométrico completo.")
            return {}

        # --- 1. MEDICIONES BÁSICAS ---
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        
        if area == 0: 
            return {}

        # --- 2. GEOMETRÍA ENVOLVENTE ---
        
        # A. Convex Hull (Envoltura Convexa)
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        hull_perimeter = cv2.arcLength(hull, True)

        # B. Bounding Box (Caja Recta)
        x, y, w, h = cv2.boundingRect(contour)
        rect_area = w * h

        # C. Rotated Rectangle (Caja Orientada Mínima - Diámetros de Feret)
        rect_rotated = cv2.minAreaRect(contour)
        (center), (width_r, height_r), angle = rect_rotated
        min_side = min(width_r, height_r)
        max_side = max(width_r, height_r)

        # D. Minimum Enclosing Circle
        (cx, cy), radius = cv2.minEnclosingCircle(contour)
        
        # E. Fit Ellipse (Ajuste de Elipse)
        ellipse = cv2.fitEllipse(contour)
        (e_center, e_axes, e_angle) = ellipse
        major_axis = max(e_axes)
        minor_axis = min(e_axes)

        # --- 3. FACTORES DE FORMA (ADIMENSIONALES) ---

        # Compacidad: Relación P^2 / A. (Círculo ~= 12.57 o 1 dependiendo de la cte)
        # Aquí usamos la fórmula normalizada P^2 / (4*pi*A) donde Círculo = 1
        compactness = (perimeter ** 2) / (4 * np.pi * area)

        # Redondez: Inverso de la compacidad (4*pi*A / P^2). Círculo = 1.
        roundness = (4 * np.pi * area) / (perimeter ** 2)

        # Solidez: Área Neta / Área Convexa. Mide la concavidad.
        solidity = float(area) / hull_area if hull_area > 0 else 0

        # Convexidad: Perímetro Convexo / Perímetro Real.
        convexity = hull_perimeter / perimeter if perimeter > 0 else 0

        # Relación de Aspecto (Aspect Ratio): Ancho / Alto del Bounding Box.
        aspect_ratio = float(w) / h

        # Elongación: Basada en el rectángulo rotado (Eje Mayor / Eje Menor).
        elongation = max_side / min_side if min_side > 0 else 0

        # Extensión (Extent): Área Neta / Área del Bounding Box.
        extent = float(area) / rect_area

        # Excentricidad: Basada en la elipse ajustada. 0 = Círculo, 1 = Línea.
        eccentricity = np.sqrt(1 - (minor_axis / major_axis) ** 2) if major_axis > 0 else 0

        # Estructurar resultados
        data = {
            "metrics": {
                "Area": int(area), 
                "Perimeter": int(perimeter),
                "Hull Area": int(hull_area)
            },
            "shape_factors": {
                "Compactness": round(compactness, 3),
                "Roundness": round(roundness, 3),
                "Solidity": round(solidity, 3),
                "Convexity": round(convexity, 3),
                "Aspect Ratio": round(aspect_ratio, 3),
                "Elongation": round(elongation, 3),
                "Extent": round(extent, 3),
                "Eccentricity": round(eccentricity, 3)
            },
            "geometry": {
                "hull": hull,
                "rect_rotated": rect_rotated,
                "ellipse": ellipse,
                "bounding_box": (x, y, w, h)
            }
        }
        return data

    def process_image(self, image_path: str):
        """
        Ejecuta el pipeline completo: Carga -> Segmentación -> Extracción -> Análisis -> Visualización.
        Integra la lógica de binarización Otsu y aproximación poligonal del usuario.
        """
        try:
            # 1. Cargar Imagen
            img = cv2.imread(image_path)
            if img is None:
                logger.error(f"No se pudo cargar la imagen en: {image_path}")
                return

            # Copia para visualización final
            vis_img = img.copy()

            # 2. Preprocesamiento y Binarización (Lógica Original)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            # Invertir binarización asumiendo objeto claro sobre fondo oscuro o viceversa según necesidad
            # Se usa THRESH_OTSU para umbral automático
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # 3. Encontrar Contornos
            contornos, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            logger.info(f"{len(contornos)} Contornos encontrados")

            if len(contornos) == 0:
                return

            # 4. Filtrar Contorno Máximo (Objeto de Interés)
            # Usamos la función max con key=contourArea para ser más eficiente que las listas paralelas
            contorno_max = max(contornos, key=cv2.contourArea)
            
            # Dibujar contorno real (Cian)
            cv2.drawContours(vis_img, [contorno_max], -1, (255, 255, 0), 3)

            # 5. Análisis de Descriptores (Uso de la Clase)
            analysis = self.calculate_geometric_descriptors(contorno_max)
            
            if not analysis:
                return

            # 6. Aproximación Poligonal (Lógica Original mejorada)
            # epsilon controla la precisión. Menor = más vértices. Mayor = más cuadrado.
            epsilon = 0.001 * cv2.arcLength(contorno_max, True)
            approx = cv2.approxPolyDP(contorno_max, epsilon, True)

            # 7. Visualización Combinada
            
            # A. Convex Hull (Violeta) - Desde el análisis
            hull = analysis['geometry']['hull']
            cv2.drawContours(vis_img, [hull], -1, (200, 50, 255), 2)
            # Etiqueta Hull
            cv2.putText(vis_img, "Hull", (50, 50), cv2.FONT_HERSHEY_PLAIN, 2, (200, 50, 255), 2)

            # B. Aproximación Poligonal (Naranja)
            cv2.drawContours(vis_img, [approx], -1, (0, 165, 255), 2)
            cv2.putText(vis_img, "Approx", (50, 90), cv2.FONT_HERSHEY_PLAIN, 2, (0, 165, 255), 2)

            # C. Bounding Box (Verde)
            x, y, w, h = analysis['geometry']['bounding_box']
            cv2.rectangle(vis_img, (x, y), (x+w, y+h), (0, 255, 0), 2)

            # D. Elipse Ajustada (Rojo) y Rectángulo Rotado (Azul)
            cv2.ellipse(vis_img, analysis['geometry']['ellipse'], (0, 0, 255), 2)
            
            # CORRECCIÓN AQUÍ: Reemplazo de np.int0 por np.int32
            rect_box = np.int32(cv2.boxPoints(analysis['geometry']['rect_rotated']))
            cv2.drawContours(vis_img, [rect_box], 0, (255, 0, 0), 2)

            # 8. Imprimir Reporte Numérico en Consola
            print("\n--- REPORTE DE DESCRIPTORES ---")
            print("Métricas Básicas:")
            for k, v in analysis['metrics'].items():
                print(f"  - {k}: {v}")
            
            print("\nFactores de Forma (Invariantes):")
            for k, v in analysis['shape_factors'].items():
                print(f"  - {k}: {v}")

            # Mostrar resultado
            cv2.imshow("Analisis de Descriptores Avanzados", vis_img)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        except Exception as e:
            logger.error(f"Error crítico en el pipeline: {e}")

# Bloque de ejecución principal
if __name__ == "__main__":
    # Ruta configurable - Asegúrate de que la imagen exista
    # Nota: Si usas una imagen diferente, ajusta la ruta aquí.
    ruta_imagen = "D:/Universidad/Clases_2025/PDI/Descriptores/lechuga.jpg"
    
    engine = ShapeAnalysisEngine()
    engine.process_image(ruta_imagen)