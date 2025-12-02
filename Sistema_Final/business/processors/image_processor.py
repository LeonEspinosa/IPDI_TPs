from tkinter import messagebox
import business.services.eye_segmentation_service as ojs


class ImageProcessor:
    """Procesa imágenes con diversas operaciones"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
    
    def _procesar_imagen(self, procesamiento_func, lbl_imagen_modificada):
        """Función genérica para procesar imágenes"""
        if not self.image_manager.verificar_imagen():
            return
        
        try:
            resultado = procesamiento_func(self.image_manager.get_original_image())
            self.image_manager.set_modified_image(resultado)
            self.image_manager.mostrar_imagen(resultado, lbl_imagen_modificada)
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la imagen: {e}")
    
    def invertir_colores(self, lbl_imagen_modificada):
        """Invierte los colores de la imagen"""
        def invertir(img):
            img_modificada = img.copy()
            pixeles = img_modificada.load()
            ancho, alto = img_modificada.size
            
            for x in range(ancho):
                for y in range(alto):
                    r, g, b = pixeles[x, y]
                    pixeles[x, y] = (255 - r, 255 - g, 255 - b)
            return img_modificada
        
        self._procesar_imagen(invertir, lbl_imagen_modificada)
    
    def procesar_ojos(self, lbl_imagen_modificada):
        """Procesa la imagen para segmentar los ojos"""
        def segmentar_ojos(img):
            im = self.image_manager.normalizar_imagen(img)
            dark_umbral = 0.20
            dark_mask = (im[:, :, 0] < dark_umbral) & (im[:, :, 1] < dark_umbral) & (im[:, :, 2] < dark_umbral)
            connected_mask = ojs.conectar_pixeles(dark_mask, distance=5)
            filtered_mask = ojs.marcar_ojos(connected_mask)
            segmented_eyes = im.copy()
            for i in range(3):
                segmented_eyes[:, :, i] = im[:, :, i] * filtered_mask
            return self.image_manager.pasar_a_pil(segmented_eyes)
        
        self._procesar_imagen(segmentar_ojos, lbl_imagen_modificada)
