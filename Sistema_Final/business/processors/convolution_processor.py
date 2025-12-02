from tkinter import messagebox
import numpy as np
import business.procesamiento_por_convolucion as ppc


class ConvolutionProcessor:
    """Procesa filtros de convolución"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
        
    def _aplicar_filtro(self, kernel, label_widget):
        if not self.image_manager.verificar_imagen():
            return
            
        try:
            # Obtener imagen original
            img = self.image_manager.get_original_image()
            # Convertir a escala de grises (L) o usar canal Y de YIQ
            # Usaremos escala de grises directa de PIL para simplificar
            img_gray = img.convert("L")
            arr_gray = np.array(img_gray, dtype=np.float32) / 255.0
            
            # Aplicar convolución
            resultado = ppc.convolucion(arr_gray, kernel)
            
            # Normalizar resultado para visualización (0-1)
            # Algunos filtros (bordes, pasaaltos) pueden dar negativos o > 1
            # Para visualización, hacemos clip.
            # Opcional: Escalar al rango 0-1 (min-max scaling) si es muy bajo
            
            # Estrategia simple: Clip 0-1
            resultado_vis = np.clip(resultado, 0.0, 1.0)
            
            img_pil = self.image_manager.pasar_a_pil(resultado_vis * 255.0)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, label_widget)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en convolución: {e}")

    def aplicar_pasabajos(self, tipo, size, label_widget):
        try:
            size = int(size)
            if tipo == "Plano":
                kernel = ppc.kernel_plano(size)
            elif tipo == "Bartlett":
                kernel = ppc.kernel_bartlett(size)
            elif tipo == "Gaussiano":
                kernel = ppc.kernel_gaussiano(size, sigma=1.0) # Sigma default
            else:
                return
            self._aplicar_filtro(kernel, label_widget)
        except Exception as e:
             messagebox.showerror("Error", f"Error configurando filtro: {e}")

    def aplicar_bordes(self, tipo, param, label_widget):
        try:
            if tipo == "Laplaciano":
                kernel = ppc.kernel_laplaciano(param) # param es 'v4' o 'v8'
            elif tipo == "Sobel":
                kernel = ppc.kernel_sobel(param) # param es orientacion
            else:
                return
            self._aplicar_filtro(kernel, label_widget)
        except Exception as e:
             messagebox.showerror("Error", f"Error configurando filtro: {e}")

    def aplicar_frecuencia(self, tipo, fc1, fc2, label_widget):
        try:
            fc1 = float(fc1)
            if tipo == "Pasaaltos":
                kernel = ppc.kernel_pasa_altos(fc1)
            elif tipo == "Pasabanda":
                fc2 = float(fc2)
                kernel = ppc.kernel_pasa_banda(fc1, fc2)
            else:
                return
            self._aplicar_filtro(kernel, label_widget)
        except Exception as e:
             messagebox.showerror("Error", f"Error configurando filtro: {e}")
