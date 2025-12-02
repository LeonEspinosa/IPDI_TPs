from tkinter import messagebox
import numpy as np
import cv2
import business.Procesamiento_Segmentacion as pseg


class SegmentationProcessor:
    """Procesa operaciones de segmentación: binarización, bordes y magic wand"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
        self.segmenter = pseg.AdvancedSegmentation()
        
    def _aplicar_segmentacion(self, operacion, label_widget):
        if not self.image_manager.verificar_imagen():
            return
            
        try:
            # Obtener imagen original
            img = self.image_manager.get_original_image()
            # Convertir PIL a numpy array (OpenCV usa BGR)
            img_array = np.array(img)
            # Convertir RGB a BGR para OpenCV
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Aplicar operación de segmentación
            resultado = operacion(img_bgr)
            
            # Convertir de vuelta a RGB si es necesario
            if len(resultado.shape) == 2:  # Imagen en escala de grises
                resultado_rgb = cv2.cvtColor(resultado, cv2.COLOR_GRAY2RGB)
            else:
                resultado_rgb = cv2.cvtColor(resultado, cv2.COLOR_BGR2RGB)
            
            img_pil = self.image_manager.pasar_a_pil(resultado_rgb)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, label_widget)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en segmentación: {e}")
    
    # Métodos de binarización
    def aplicar_binarizacion_50(self, label_widget):
        self._aplicar_segmentacion(self.segmenter.threshold_median_50, label_widget)
    
    def aplicar_binarizacion_bimodal(self, label_widget):
        self._aplicar_segmentacion(self.segmenter.threshold_two_modes, label_widget)
    
    def aplicar_binarizacion_otsu(self, label_widget):
        self._aplicar_segmentacion(self.segmenter.threshold_otsu, label_widget)
    
    # Métodos de detección de bordes
    def aplicar_bordes_laplaciano(self, label_widget):
        self._aplicar_segmentacion(self.segmenter.edge_laplacian, label_widget)
    
    def aplicar_bordes_morfologico(self, kernel_size, label_widget):
        operacion = lambda img: self.segmenter.edge_morphological(img, kernel_size)
        self._aplicar_segmentacion(operacion, label_widget)
    
    def aplicar_marching_squares(self, label_widget):
        self._aplicar_segmentacion(self.segmenter.edge_marching_squares, label_widget)
    
    # Magic Wand
    def aplicar_magic_wand(self, seed_point, tolerance, label_widget):
        if not self.image_manager.verificar_imagen():
            return
            
        try:
            img = self.image_manager.get_original_image()
            img_array = np.array(img)
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Aplicar magic wand
            mask = self.segmenter.magic_wand(img_bgr, seed_point, tolerance)
            
            # Crear imagen con la máscara aplicada
            resultado = img_bgr.copy()
            # Resaltar área seleccionada con color verde
            resultado[mask > 0] = [0, 255, 0]
            
            resultado_rgb = cv2.cvtColor(resultado, cv2.COLOR_BGR2RGB)
            img_pil = self.image_manager.pasar_a_pil(resultado_rgb)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, label_widget)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en magic wand: {e}")
