import cv2
import numpy as np
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from typing import Dict, Any, Tuple, List, Optional
from PIL import Image


class ShapeDescriptorProcessor:
    """
    Procesador de descriptores de forma adaptado para Sistema_Final.
    Asume imágenes pre-binarizadas.
    """
    
    def __init__(self):
        self.binary: Optional[np.ndarray] = None
        self.skeleton: Optional[np.ndarray] = None
        self.results_cache: List[Dict[str, Any]] = []
        self.polygon_epsilon_factor: float = 0.01  # Configurable epsilon for polygon approximation
        self.visualization_layers = {
            'contour': False,
            'polygon': False,
            'convex_hull': False,
            'bbox_minimax': False,
            'bbox_bestfit': False,
            'min_circle': False,
            'skeleton': False
        }
    
    def load_binary_image(self, img_pil: Image.Image) -> bool:
        """
        Carga imagen PIL, maneja canales (RGBA) y asegura fondo negro para findContours.
        """
        try:
            # Convertir PIL a numpy
            img_array = np.array(img_pil)
            
            # Manejo de canales
            if len(img_array.shape) == 3:
                if img_array.shape[2] == 4: # RGBA
                    # Convertir a gris ignorando transparencia o usándola como máscara si es necesario
                    # Por ahora, conversión directa suele funcionar si el alpha no es crítico
                    self.binary = cv2.cvtColor(img_array, cv2.COLOR_RGBA2GRAY)
                else: # RGB/BGR
                    self.binary = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                self.binary = img_array.copy()
            
            # Asegurar binarización estricta (0 o 255)
            _, self.binary = cv2.threshold(self.binary, 127, 255, cv2.THRESH_BINARY)
            
            # --- CORRECCIÓN AUTOMÁTICA DE FONDO ---
            # cv2.findContours asume objetos BLANCOS sobre fondo NEGRO.
            # Si la imagen es un dibujo (líneas negras sobre blanco), fallará.
            # Heurística: Revisar los bordes. Si la mayoría son blancos, es fondo blanco -> Invertir.
            h, w = self.binary.shape
            # Tomar muestras de los bordes
            border_top = self.binary[0, :]
            border_bottom = self.binary[h-1, :]
            border_left = self.binary[:, 0]
            border_right = self.binary[:, w-1]
            
            total_border_pixels = 2*w + 2*h
            white_border_pixels = np.sum(border_top == 255) + np.sum(border_bottom == 255) + \
                                  np.sum(border_left == 255) + np.sum(border_right == 255)
            
            # Si más del 50% del borde es blanco, asumimos fondo blanco e invertimos
            if white_border_pixels > total_border_pixels * 0.5:
                self.binary = cv2.bitwise_not(self.binary)
            
            return True
        except Exception as e:
            print(f"Error cargando imagen: {e}")
            return False
    
    def generate_skeleton(self) -> None:
        """Genera el esqueleto topológico (eje medio)"""
        if self.binary is None:
            return
        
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
    
    # --- CHAINCODE FUNCTIONS ---
    
    def get_chain_code_8(self, contour: np.ndarray) -> List[int]:
        """Genera Código de Cadena de 8 direcciones (Freeman Chain Code)"""
        if contour is None or len(contour) < 2:
            return []
        pts = contour.squeeze()
        if pts.ndim == 1:
            return []
        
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
    
    def get_chain_code_4(self, contour: np.ndarray) -> List[int]:
        """Genera Código de Cadena de 4 direcciones (solo horizontal/vertical)
        Aproxima movimientos diagonales a la dirección más cercana.
        """
        if contour is None or len(contour) < 2:
            return []
        pts = contour.squeeze()
        if pts.ndim == 1:
            return []
        
        # Solo 4 direcciones: derecha(0), arriba(2), izquierda(4), abajo(6)
        code_map_4 = {
            (1, 0): 0,   # derecha
            (0, -1): 2,  # arriba
            (-1, 0): 4,  # izquierda
            (0, 1): 6    # abajo
        }
        
        chain = []
        for i in range(len(pts) - 1):
            dx = np.clip(pts[i+1][0] - pts[i][0], -1, 1)
            dy = np.clip(pts[i+1][1] - pts[i][1], -1, 1)
            
            # Si es movimiento puro horizontal/vertical, usar directamente
            if (dx, dy) in code_map_4:
                chain.append(code_map_4[(dx, dy)])
            else:
                # Aproximar diagonales: priorizar la dirección de mayor magnitud
                if abs(dx) > abs(dy):
                    # Movimiento más horizontal
                    chain.append(code_map_4.get((int(np.sign(dx)), 0), 0))
                else:
                    # Movimiento más vertical
                    chain.append(code_map_4.get((0, int(np.sign(dy))), 2))
        return chain
    
    def calculate_curvature(self, contour: np.ndarray, k: int = None) -> Tuple[np.ndarray, float]:
        """Calcula la curvatura diferencial basada en k-vecinos.
        k es adaptativo si no se especifica: 5% de los puntos, mínimo 2, máximo 10.
        """
        if contour is None or len(contour) < 3:
            return np.array([]), 0.0
        
        pts = contour.squeeze()
        n_points = len(pts)
        
        # k adaptativo si no se especifica
        if k is None:
            k = max(2, min(10, n_points // 20))  # 5% de los puntos
        
        # Asegurar que k no sea demasiado grande para el contorno
        if n_points < 2*k + 1:
            k = max(1, n_points // 3)
        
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
        """Calcula la Signatura (Centroide -> Distancia Radial)
        Retorna ángulos y distancias ordenados por ángulo para visualización continua.
        """
        M = cv2.moments(contour)
        if M["m00"] == 0:
            return np.array([]), np.array([])
        
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        
        pts = contour.squeeze()
        if pts.ndim == 1:
            pts = pts.reshape(-1, 2)
        
        distances = []
        angles = []
        
        for p in pts:
            dx = p[0] - cx
            dy = p[1] - cy
            r = math.sqrt(dx**2 + dy**2)
            theta = math.atan2(dy, dx)
            distances.append(r)
            angles.append(theta)
        
        # Ordenar por ángulo para visualización continua
        sorted_indices = np.argsort(angles)
        angles_sorted = np.array(angles)[sorted_indices]
        distances_sorted = np.array(distances)[sorted_indices]
        
        return angles_sorted, distances_sorted
    
    def calculate_projections(self, binary_img: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Calcula proyecciones X e Y"""
        # Proyección X: suma por columnas
        proj_x = np.sum(binary_img // 255, axis=0)
        # Proyección Y: suma por filas
        proj_y = np.sum(binary_img // 255, axis=1)
        return proj_x, proj_y
    
    def analyze_shape(self, pixels_per_unit: float = 1.0, unit_name: str = "px", 
                     min_area: float = 50.0) -> List[Dict[str, Any]]:
        """
        Analiza todos los contornos encontrados y calcula descriptores
        """
        if self.binary is None:
            return []
        
        contours, _ = cv2.findContours(self.binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        results = []
        
        if not contours:
            return []
        
        # Contador para IDs consecutivos (solo objetos válidos)
        object_id = 1
        
        for idx, cnt in enumerate(contours):
            area_px = cv2.contourArea(cnt)
            if area_px < min_area:
                continue
            
            # Geometría básica
            perimeter_l2_px = cv2.arcLength(cnt, True)
            area_real = area_px / (pixels_per_unit ** 2)
            perimeter_real = perimeter_l2_px / pixels_per_unit
            
            hull = cv2.convexHull(cnt)
            hull_area_px = cv2.contourArea(hull)
            hull_perimeter_px = cv2.arcLength(hull, True)
            
            x, y, w, h = cv2.boundingRect(cnt)
            rect_fit = cv2.minAreaRect(cnt)
            (w_fit, h_fit) = rect_fit[1]
            
            # Círculo mínimo
            (cx, cy), radius = cv2.minEnclosingCircle(cnt)
            
            # Aproximación poligonal (usar epsilon configurable)
            epsilon = self.polygon_epsilon_factor * perimeter_l2_px
            approx_poly = cv2.approxPolyDP(cnt, epsilon, True)
            
            # Esqueleto local
            mask = np.zeros_like(self.binary)
            cv2.drawContours(mask, [cnt], -1, 255, -1)
            
            fiber_length_px = 0
            if self.skeleton is not None:
                object_skeleton = cv2.bitwise_and(self.skeleton, self.skeleton, mask=mask)
                fiber_length_px = cv2.countNonZero(object_skeleton)
            
            fiber_width_px = area_px / fiber_length_px if fiber_length_px > 0 else 0
            
            # Chaincodes
            chain_8 = self.get_chain_code_8(cnt)
            chain_4 = self.get_chain_code_4(cnt)
            
            # Curvatura y signatura
            curvatures, mean_curvature = self.calculate_curvature(cnt)
            angles, distances = self.calculate_signature(cnt)
            
            # Factores de forma
            compactness = (perimeter_l2_px ** 2) / (4 * np.pi * area_px) if area_px > 0 else 0
            roundness = (4 * np.pi * area_px) / (perimeter_l2_px ** 2) if perimeter_l2_px > 0 else 0
            solidity = area_px / hull_area_px if hull_area_px > 0 else 0
            convexity = hull_perimeter_px / perimeter_l2_px if perimeter_l2_px > 0 else 0
            
            min_fit = min(w_fit, h_fit)
            max_fit = max(w_fit, h_fit)
            elong_bestfit = max_fit / min_fit if min_fit > 0 else 0
            elong_bbox = max(w, h) / min(w, h) if min(w, h) > 0 else 0
            
            extent = area_px / (w * h) if (w * h) > 0 else 0
            
            # Excentricidad (usando momentos)
            M = cv2.moments(cnt)
            eccentricity = 0
            if M["m00"] > 0:
                mu20 = M["mu20"] / M["m00"]
                mu02 = M["mu02"] / M["m00"]
                mu11 = M["mu11"] / M["m00"]
                
                common = np.sqrt(4*mu11**2 + (mu20-mu02)**2)
                lambda1 = (mu20 + mu02 + common) / 2
                lambda2 = (mu20 + mu02 - common) / 2
                
                if lambda1 > 0:
                    eccentricity = np.sqrt(1 - lambda2/lambda1)
            
            object_data = {
                "id": object_id,  # ID consecutivo desde 1
                "geometry": {
                    "contour": cnt,
                    "hull": hull,
                    "approx_poly": approx_poly,
                    "rect_box": (x, y, w, h),
                    "rect_fit": rect_fit,
                    "min_circle": ((int(cx), int(cy)), int(radius)),
                    "centroid": (int(x + w/2), int(y + h/2))
                },
                "metrics": {
                    "Area (px)": int(area_px),
                    "Area Convexa (px)": int(hull_area_px),
                    "Perim L2 (px)": round(perimeter_l2_px, 2),
                    "Perim Convexo (px)": round(hull_perimeter_px, 2),
                    "Fiber Len (px)": int(fiber_length_px),
                    "Fiber Width (px)": round(fiber_width_px, 2),
                    f"Area ({unit_name}²)": round(area_real, 4),
                    f"Perim ({unit_name})": round(perimeter_real, 4),
                },
                "factors": {
                    "Compacidad": round(compactness, 3),
                    "Redondez": round(roundness, 3),
                    "Solidez": round(solidity, 3),
                    "Convexidad": round(convexity, 3),
                    "Elong (BestFit)": round(elong_bestfit, 3),
                    "Elong (BBox)": round(elong_bbox, 3),
                    "Extent": round(extent, 3),
                    "Excentricidad": round(eccentricity, 3),
                    "Curvatura Media": round(mean_curvature, 3)
                },
                "boundary": {
                    "chain_code_8": chain_8,
                    "chain_code_4": chain_4,
                    "signature_angles": angles,
                    "signature_distances": distances,
                    "curvatures": curvatures
                }
            }
            results.append(object_data)
            object_id += 1  # Incrementar ID para el siguiente objeto válido
        
        self.results_cache = results
        return results
    
    def generate_visualization(self, base_image: np.ndarray, results: List[Dict[str, Any]], show_ids: bool = False) -> np.ndarray:
        """Genera visualización con capas activables"""
        vis_img = base_image.copy()
        if len(vis_img.shape) == 2:
            vis_img = cv2.cvtColor(vis_img, cv2.COLOR_GRAY2BGR)
        
        for obj in results:
            geo = obj['geometry']
            
            # Contorno (con opción de chaincode visual)
            if self.visualization_layers['contour']:
                cv2.drawContours(vis_img, [geo['contour']], -1, (0, 255, 255), 2)
                # Agregar visualización de chaincode si está activo el contorno
                self.draw_chain_code_visual(vis_img, geo['contour'], step=20)
            
            # Aproximación poligonal
            if self.visualization_layers['polygon']:
                cv2.drawContours(vis_img, [geo['approx_poly']], -1, (255, 0, 255), 2)
            
            # Convex Hull
            if self.visualization_layers['convex_hull']:
                cv2.drawContours(vis_img, [geo['hull']], -1, (0, 255, 0), 2)
            
            # Bounding Box Minimax
            if self.visualization_layers['bbox_minimax']:
                x, y, w, h = geo['rect_box']
                cv2.rectangle(vis_img, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Bounding Box Best-Fit
            if self.visualization_layers['bbox_bestfit']:
                box = cv2.boxPoints(geo['rect_fit'])
                box = np.int0(box)
                cv2.drawContours(vis_img, [box], 0, (255, 128, 0), 2)
            
            # Círculo mínimo
            if self.visualization_layers['min_circle']:
                center, radius = geo['min_circle']
                cv2.circle(vis_img, center, radius, (0, 128, 255), 2)
            
            # Esqueleto
            if self.visualization_layers['skeleton'] and self.skeleton is not None:
                # Crear máscara del objeto
                mask = np.zeros_like(self.binary)
                cv2.drawContours(mask, [geo['contour']], -1, 255, -1)
                object_skeleton = cv2.bitwise_and(self.skeleton, self.skeleton, mask=mask)
                # Superponer esqueleto en rojo
                vis_img[object_skeleton > 0] = [0, 0, 255]
            
            # Dibujar ID del objeto
            if show_ids:
                cx, cy = geo['centroid']
                cv2.putText(vis_img, str(obj['id']), (cx - 10, cy - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        
        return vis_img

    def draw_chain_code_visual(self, img: np.ndarray, contour: np.ndarray, step: int = 10):
        """Dibuja flechas de Chain Code"""
        pts = contour.squeeze()
        if pts.ndim < 2 or len(pts) < step:
            return
        
        for i in range(0, len(pts) - step, step):
            pt1 = tuple(pts[i])
            pt2 = tuple(pts[i+step])
            # Dibujar flecha roja pequeña
            cv2.arrowedLine(img, pt1, pt2, (0, 0, 255), 1, tipLength=0.3)

    def get_signature_plot_image(self, obj_index: int = 0) -> Optional[np.ndarray]:
        """Genera imagen del gráfico de signatura con escala fija"""
        if not self.results_cache or obj_index >= len(self.results_cache):
            return None
            
        obj = self.results_cache[obj_index]
        angles = obj['boundary']['signature_angles']
        distances = obj['boundary']['signature_distances']
        
        if len(angles) == 0: return None

        # Configurar figura
        fig = plt.figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)
        
        ax.plot(angles, distances, color='blue', linewidth=1.5)
        ax.set_title(f"Signatura (Objeto ID: {obj['id']})")
        ax.set_xlabel("Ángulo (radianes)")
        ax.set_ylabel("Distancia al Centroide")
        ax.grid(True, alpha=0.3)
        
        # Escala dinámica con 10% de margen
        if len(distances) > 0:
            max_dist = np.max(distances)
            margin = max_dist * 0.1
            ax.set_ylim(0, max_dist + margin)
        else:
            ax.set_ylim(0, 10)
        
        # Renderizar a array (método compatible con matplotlib moderno)
        fig.canvas.draw()
        # Usar buffer_rgba() en lugar de tostring_rgb() deprecado
        buf = fig.canvas.buffer_rgba()
        img_arr = np.asarray(buf)
        # Convertir RGBA a RGB
        img_rgb = img_arr[:, :, :3]
        
        # Convertir RGB a BGR para OpenCV/Tkinter
        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
        plt.close(fig)
        
        return img_bgr

    def get_curvature_plot_image(self, obj_index: int = 0) -> Optional[np.ndarray]:
        """Genera imagen del gráfico de curvatura con escala fija"""
        if not self.results_cache or obj_index >= len(self.results_cache):
            return None
            
        obj = self.results_cache[obj_index]
        curvatures = obj['boundary']['curvatures']
        
        if len(curvatures) == 0: return None

        # Configurar figura
        fig = plt.figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)
        
        ax.plot(range(len(curvatures)), curvatures, color='red', linewidth=1.5)
        ax.set_title(f"Curvatura (Objeto ID: {obj['id']})")
        ax.set_xlabel("Índice del Punto")
        ax.set_ylabel("Ángulo (radianes)")
        ax.grid(True, alpha=0.3)
        
        # Escala dinámica con 10% de margen
        if len(curvatures) > 0:
            max_curv = np.max(curvatures)
            margin = max(max_curv * 0.1, 0.1)  # Mínimo 0.1 de margen
            ax.set_ylim(0, max_curv + margin)
        else:
            ax.set_ylim(0, 1.0)
        
        # Renderizar a array (método compatible con matplotlib moderno)
        fig.canvas.draw()
        # Usar buffer_rgba() en lugar de tostring_rgb() deprecado
        buf = fig.canvas.buffer_rgba()
        img_arr = np.asarray(buf)
        # Convertir RGBA a RGB
        img_rgb = img_arr[:, :, :3]
        
        # Convertir RGB a BGR
        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
        plt.close(fig)
        
        return img_bgr
