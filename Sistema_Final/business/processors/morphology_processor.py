from tkinter import messagebox
import numpy as np
import cv2
import business.Procesamiento_Morfologico as pm


class MorphologyProcessor:
    """Procesa operaciones morfológicas en escala de grises"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
        self.morphology = pm.GrayscaleMorphology()
        
    def _aplicar_operacion(self, operacion, kernel_size, label_widget):
        if not self.image_manager.verificar_imagen():
            return
            
        try:
            # Obtener imagen original
            img = self.image_manager.get_original_image()
            # Convertir PIL a numpy array (OpenCV usa BGR)
            img_array = np.array(img)
            # Convertir RGB a BGR para OpenCV
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Aplicar operación morfológica
            resultado = operacion(img_bgr, kernel_size)
            
            # Convertir de vuelta a RGB
            resultado_rgb = cv2.cvtColor(resultado, cv2.COLOR_GRAY2RGB)
            
            img_pil = self.image_manager.pasar_a_pil(resultado_rgb)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, label_widget)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en morfología: {e}")

    def aplicar_erosion(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.erode, kernel_size, label_widget)

    def aplicar_dilatacion(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.dilate, kernel_size, label_widget)

    def aplicar_apertura(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.opening, kernel_size, label_widget)

    def aplicar_cierre(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.closing, kernel_size, label_widget)

    def aplicar_gradiente(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.morphological_gradient, kernel_size, label_widget)

    def aplicar_borde_externo(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.external_boundary, kernel_size, label_widget)

    def aplicar_borde_interno(self, kernel_size, label_widget):
        self._aplicar_operacion(self.morphology.internal_boundary, kernel_size, label_widget)

    def aplicar_mediana(self, kernel_size, label_widget):
        # Mediana solo acepta int, no tupla
        k = kernel_size if isinstance(kernel_size, int) else kernel_size[0]
        self._aplicar_operacion(self.morphology.median_filter, k, label_widget)
