from tkinter import messagebox
from PIL import Image, ImageTk
import numpy as np


class ImageManager:
    """Gestiona el estado de las imágenes y operaciones básicas"""
    
    def __init__(self):
        self.original_image = None
        self.modified_image = None
        self.secondary_image = None

    def set_original_image(self, img): self.original_image = img
    def get_original_image(self): return self.original_image

    def set_modified_image(self, img): self.modified_image = img
    def get_modified_image(self): return self.modified_image

    def set_secondary_image(self, img): self.secondary_image = img
    def get_secondary_image(self): return self.secondary_image
    
    @staticmethod
    def normalizar_imagen(img):
        """Normaliza una imagen al rango [0, 1]"""
        im = np.array(img)
        return np.clip(im / 255.0, 0.0, 1.0)
    
    @staticmethod
    def pasar_a_pil(img):
        """Convierte un array numpy a imagen PIL (0-255)"""
        img_uint8 = np.clip(img, 0, 255).astype(np.uint8)
        return Image.fromarray(img_uint8)
    
    @staticmethod
    def mostrar_imagen(img, label_widget, tamaño=(700, 700)):
        """Muestra una imagen en un widget de label"""
        img_redimensionada = img.copy()
        img_redimensionada.thumbnail(tamaño, Image.Resampling.LANCZOS)
        imagen_tk = ImageTk.PhotoImage(img_redimensionada)
        label_widget.configure(image=imagen_tk, text="")
        label_widget.image = imagen_tk
        return imagen_tk
    
    def verificar_imagen(self, imagen=None):
        """Verifica si hay una imagen disponible"""
        if imagen is None:
            imagen = self.original_image
        if imagen is None:
            messagebox.showwarning("Advertencia", "Primero abre una imagen.")
            return False
        return True
