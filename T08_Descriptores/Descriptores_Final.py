import cv2
import numpy as np
import logging
import math
import matplotlib
# Configurar backend no interactivo para evitar conflicto de hilos con OpenCV
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from typing import Dict, Any, Tuple, List, Optional

# Configuración de Logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger('IPDI_Multi_Descriptors')

class ShapeDescriptorsPipeline:
    """
    Sistema avanzado de análisis de descriptores de forma para múltiples objetos.
    Integra calibración métrica, esqueletonización y análisis de contornos múltiples.
    """

    def __init__(self):
        self.image: Optional[np.ndarray] = None
        self.gray: Optional[np.ndarray] = None
        self.binary: Optional[np.ndarray] = None
        self.skeleton: Optional[np.ndarray] = None
        self.results_cache: List[Dict[str, Any]] = []

    # --- 1. CARGA Y PREPROCESAMIENTO ---

    def load_image(self, path: str) -> bool:
        """Carga la imagen desde la ruta especificada."""
        self.image = cv2.imread(path)
        if self.image is None:
            logger.error(f"Error al cargar imagen: {path}")
            return False
        return True

    def preprocess_image(self) -> None:
        """Convierte a escala de grises y aplica filtro de suavizado Gaussiano."""
        if self.image is not None:
            if self.image.ndim == 3:
                self.gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
            else:
                self.gray = self.image.copy()
            self.gray = cv2.GaussianBlur(self.gray, (5, 5), 0)

    def segment_image(self, inverse: bool = True) -> None:
        """Binarización automática usando el método de Otsu."""
        if self.gray is None: return
        
        type_thresh = cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU if inverse else cv2.THRESH_BINARY + cv2.THRESH_OTSU
        _, self.binary = cv2.threshold(self.gray, 0, 255, type_thresh)

    def generate_skeleton(self) -> None:
        """Genera el esqueleto topológico (eje medio) global de la imagen binaria."""
        if self.binary is None: return
        
        img = self.binary.copy()
        skel = np.zeros(img.shape, np.uint8)
        element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
        
        while True:
            eroded = cv2.erode(img, element)
            temp = cv2.dilate(eroded, element)
            temp = cv2.subtract(img, temp)
            skel = cv2.bitwise_or(skel, temp)
            img = eroded.copy()
            
            if cv2.countNonZero(img) == 0:
                break
        self.skeleton = skel

    # --- 2. ANÁLISIS DE FRONTERAS (Helpers) ---

    def get_chain_code_8(self, contour: np.ndarray) -> List[int]:
        """Genera Código de Cadena de 8 direcciones (Freeman Chain Code)."""
        if contour is None or len(contour) < 2: return []
        pts = contour.squeeze()
        if pts.ndim == 1: return []
        
        code_map = {
            (1, 0): 0, (1, -1): 1, (0, -1): 2, (-1, -1): 3,
            (-1, 0): 4, (-1, 1): 5, (0, 1): 6, (1, 1): 7
        }
        
        chain = []
        for i in range(len(pts) - 1):
            dx = np.clip(pts[i+1][0] - pts[i][0], -1, 1)
            dy = np.clip(pts[i+1][1] - pts[i][1], -1, 1)
            if (dx, dy) in code_map:
                chain.append(code_map[(dx, dy)])
        return chain

    def calculate_perimeter_by_norm(self, contour: np.ndarray, norm_type: int) -> float:
        """Calcula perímetro usando diferentes métricas (L1, L2, Linf)."""
        if contour is None or len(contour) < 2: return 0.0
        pts = contour.squeeze()
        perimeter = 0.0
        
        for i in range(len(pts)):
            p1 = pts[i]
            p2 = pts[(i + 1) % len(pts)]
            dx = abs(p1[0] - p2[0])
            dy = abs(p1[1] - p2[1])
            
            if norm_type == 1: dist = dx + dy
            elif norm_type == 2: dist = math.sqrt(dx**2 + dy**2)
            else: dist = max(dx, dy)
            perimeter += dist
        return perimeter

    def calculate_curvature(self, contour: np.ndarray, k: int = 5) -> Tuple[np.ndarray, float]:
        """Calcula la curvatura diferencial basada en k-vecinos."""
        if contour is None or len(contour) < 2*k + 1: 
            return np.array([]), 0.0
            
        pts = contour.squeeze()
        n_points = len(pts)
        curvatures = []
        
        for i in range(n_points):
            p_minus = pts[(i - k) % n_points]
            p_curr = pts[i]
            p_plus = pts[(i + k) % n_points]
            
            v1 = p_curr - p_minus
            v2 = p_plus - p_curr
            
            norm1 = np.linalg.norm(v1)
            norm2 = np.linalg.norm(v2)
            
            if norm1 == 0 or norm2 == 0:
                angle = 0.0
            else:
                cos_angle = np.dot(v1, v2) / (norm1 * norm2)
                cos_angle = np.clip(cos_angle, -1.0, 1.0)
                angle = np.arccos(cos_angle)
            
            curvatures.append(angle)
            
        curvatures_arr = np.array(curvatures)
        return curvatures_arr, float(np.mean(curvatures_arr))

    def calculate_signature(self, contour: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Calcula la Signatura (Centroide -> Distancia Radial)."""
        M = cv2.moments(contour)
        if M["m00"] == 0: return np.array([]), np.array([])
        
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        
        pts = contour.squeeze()
        if pts.ndim == 1: pts = pts.reshape(-1, 2)

        distances = []
        angles = []
        
        for p in pts:
            dx = p[0] - cx
            dy = p[1] - cy
            r = math.sqrt(dx**2 + dy**2)
            theta = math.atan2(dy, dx)
            distances.append(r)
            angles.append(theta)
            
        return np.array(angles), np.array(distances)

    # --- 3. CÁLCULO DE DESCRIPTORES ---

    def analyze_all_shapes(self, pixels_per_unit: float = 1.0, unit_name: str = "px", min_area: float = 50.0) -> List[Dict[str, Any]]:
        """
        Itera sobre todos los contornos encontrados y calcula descriptores.
        """
        if self.binary is None: return []
        
        contours, _ = cv2.findContours(self.binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        results = []

        if not contours: return []
        
        logger.info(f"Contornos detectados: {len(contours)}. Procesando objetos con Area > {min_area} px.")

        for idx, cnt in enumerate(contours):
            area_px = cv2.contourArea(cnt)
            if area_px < min_area:
                continue

            # Geometría
            perimeter_l2_px = cv2.arcLength(cnt, True)
            area_real = area_px / (pixels_per_unit ** 2)
            perimeter_real = perimeter_l2_px / pixels_per_unit

            hull = cv2.convexHull(cnt)
            hull_area_px = cv2.contourArea(hull)
            hull_perimeter_px = cv2.arcLength(hull, True)
            
            x, y, w, h = cv2.boundingRect(cnt)
            rect_fit = cv2.minAreaRect(cnt)
            (w_fit, h_fit) = rect_fit[1]
            
            # Esqueleto Local
            mask = np.zeros_like(self.binary)
            cv2.drawContours(mask, [cnt], -1, 255, -1)
            
            fiber_length_px = 0
            if self.skeleton is not None:
                object_skeleton = cv2.bitwise_and(self.skeleton, self.skeleton, mask=mask)
                fiber_length_px = cv2.countNonZero(object_skeleton)
            
            fiber_width_px = area_px / fiber_length_px if fiber_length_px > 0 else 0

            # Descriptores
            chain_8 = self.get_chain_code_8(cnt)
            curvatures, mean_curvature = self.calculate_curvature(cnt)

            compactness = (perimeter_l2_px ** 2) / (4 * np.pi * area_px) if area_px > 0 else 0
            roundness = (4 * np.pi * area_px) / (perimeter_l2_px ** 2) if perimeter_l2_px > 0 else 0
            solidity = area_px / hull_area_px if hull_area_px > 0 else 0
            
            min_fit = min(w_fit, h_fit)
            max_fit = max(w_fit, h_fit)
            elong_bestfit = max_fit / min_fit if min_fit > 0 else 0

            object_data = {
                "id": idx + 1,
                "geometry": {
                    "contour": cnt,
                    "hull": hull,
                    "rect_box": (x, y, w, h),
                    "rect_fit": rect_fit,
                    "centroid": (int(x + w/2), int(y + h/2)) 
                },
                "metrics": {
                    "Area (px)": int(area_px),
                    "Perim L2 (px)": int(perimeter_l2_px),
                    "Fiber Len (px)": int(fiber_length_px),
                    f"Area ({unit_name}2)": round(area_real, 2),
                    f"Perim ({unit_name})": round(perimeter_real, 2),
                },
                "factors": {
                    "Compacidad": round(compactness, 3),
                    "Redondez": round(roundness, 3),
                    "Solidez": round(solidity, 3),
                    "Elong (BestFit)": round(elong_bestfit, 3),
                    "Curvatura Media": round(mean_curvature, 3)
                },
                "raw_data": {
                    "chain_code": chain_8,
                    "contour_pts": cnt
                }
            }
            results.append(object_data)
            
        self.results_cache = results
        return results

    # --- 4. VISUALIZACIÓN ROBUSTA (Fix Thread Error & Matplotlib 3.8+) ---

    def draw_chain_code_visual(self, img: np.ndarray, contour: np.ndarray, step: int = 10):
        """Dibuja flechas de Chain Code."""
        pts = contour.squeeze()
        if pts.ndim < 2 or len(pts) < step: return
        
        for i in range(0, len(pts) - step, step):
            pt1 = tuple(pts[i])
            pt2 = tuple(pts[i+step])
            cv2.arrowedLine(img, pt1, pt2, (0, 0, 255), 1, tipLength=0.3)

    def generate_metrics_plot_image(self, object_data: Dict[str, Any], unit: str) -> Optional[np.ndarray]:
        """
        Genera gráficos de Matplotlib y los convierte a imagen OpenCV (NumPy array).
        FIX: Actualizado para compatibilidad con Matplotlib 3.8+ (buffer_rgba).
        """
        cnt = object_data['geometry']['contour']
        obj_id = object_data['id']
        
        angles, dists = self.calculate_signature(cnt)
        curvs, _ = self.calculate_curvature(cnt)
        
        if len(angles) == 0: return None

        # Crear figura sin mostrarla (Backend Agg)
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 3))
        fig.suptitle(f"ID {obj_id}: Signatura & Curvatura", fontsize=10)

        # Signatura
        ax1.plot(angles, dists, color='blue', linewidth=1)
        ax1.set_title("Signatura", fontsize=8)
        ax1.set_ylabel(f"Dist ({unit})", fontsize=7)
        ax1.tick_params(labelsize=6)
        
        # Curvatura
        ax2.plot(range(len(curvs)), curvs, color='red', alpha=0.6, linewidth=1)
        ax2.set_title("Curvatura", fontsize=8)
        ax2.tick_params(labelsize=6)
        
        plt.tight_layout()
        
        # --- RENDERIZADO A BUFFER (Moderno) ---
        fig.canvas.draw()
        
        # Usamos buffer_rgba() que es el estándar moderno en lugar de tostring_rgb()
        img_arr = np.asarray(fig.canvas.buffer_rgba())
        
        # Convertir RGBA (Matplotlib) a BGR (OpenCV)
        # Importante: OpenCV usa BGR, Matplotlib Agg usa RGBA
        img_bgr = cv2.cvtColor(img_arr, cv2.COLOR_RGBA2BGR)
        
        plt.close(fig) # Limpieza crítica de memoria
        
        return img_bgr

    def execute_pipeline(self, image_path: str, pixel_size: float = 1.0, unit: str = "px", show_graphs: bool = True) -> None:
        """Orquesta el proceso completo."""
        if not self.load_image(image_path): return
        
        self.preprocess_image()
        self.segment_image()
        self.generate_skeleton()
        
        objects_data = self.analyze_all_shapes(pixels_per_unit=pixel_size, unit_name=unit, min_area=50)
        
        if not objects_data:
            logger.warning("No se encontraron objetos válidos.")
            return

        vis_img = self.image.copy()
        
        print(f"\n--- REPORTE: {len(objects_data)} OBJETOS DETECTADOS ---")

        for obj in objects_data:
            geo = obj['geometry']
            idx = obj['id']
            
            # Dibujo Visual
            cv2.drawContours(vis_img, [geo['contour']], -1, (0, 255, 255), 2)
            x, y, w, h = geo['rect_box']
            cv2.rectangle(vis_img, (x, y), (x+w, y+h), (0, 255, 0), 1)
            cv2.putText(vis_img, f"ID:{idx}", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            self.draw_chain_code_visual(vis_img, geo['contour'], step=20)
            
            # Consola
            print(f"\n[OBJETO ID: {idx}]")
            print("  |-- Métricas:", ", ".join([f"{k}:{v}" for k, v in obj['metrics'].items()]))
            print("  |-- Factores:", ", ".join([f"{k}:{v}" for k, v in obj['factors'].items()]))
            
            # Gráficos como ventanas OpenCV
            if show_graphs:
                plot_img = self.generate_metrics_plot_image(obj, unit)
                if plot_img is not None:
                    cv2.imshow(f"Graficos ID:{idx}", plot_img)

        # Mostrar Imagen Principal
        if vis_img.shape[0] > 800:
            scale = 800 / vis_img.shape[0]
            vis_img = cv2.resize(vis_img, None, fx=scale, fy=scale)
            
        cv2.imshow("Deteccion Multi-Objeto", vis_img)
        
        # Mostrar Esqueleto Global (Agregado)
        if self.skeleton is not None:
            skel_display = self.skeleton.copy()
            # Redimensionar visualización del esqueleto si es muy grande
            if skel_display.shape[0] > 800:
                scale = 800 / skel_display.shape[0]
                skel_display = cv2.resize(skel_display, None, fx=scale, fy=scale)
            cv2.imshow("Esqueleto Global", skel_display)
        
        print("\n[INFO] Presione cualquier tecla en las ventanas para salir...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

if __name__ == "__main__":
    ruta = "D:/Universidad/Clases_2025/PDI/Descriptores/pondbinarizada.png"
    
    FACTOR_CALIBRACION = 1.0  
    UNIDAD = "px"
    
    pipeline = ShapeDescriptorsPipeline()
    pipeline.execute_pipeline(ruta, pixel_size=FACTOR_CALIBRACION, unit=UNIDAD, show_graphs=True)