from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import Segmentar_ojos as ojs
import app as conv


class ImageManager:
    """Gestiona el estado de las imágenes y operaciones básicas"""
    
    def __init__(self):
        self.imagen_original = None
        self.imagen_modificada = None
    
    def set_original_image(self, image):
        self.imagen_original = image
    
    def set_modified_image(self, image):
        self.imagen_modificada = image
    
    def get_original_image(self):
        return self.imagen_original
    
    def get_modified_image(self):
        return self.imagen_modificada
    
    @staticmethod
    def normalizar_imagen(img):
        """Normaliza una imagen al rango [0, 1]"""
        im = np.array(img)
        return np.clip(im / 255.0, 0.0, 1.0)
    
    @staticmethod
    def pasar_a_pil(img):
        """Convierte un array numpy a imagen PIL"""
        imagen_array = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        return Image.fromarray(imagen_array)
    
    @staticmethod
    def mostrar_imagen(img, label_widget, tamaño=(800, 800)):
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
            imagen = self.imagen_original
        if imagen is None:
            messagebox.showwarning("Advertencia", "Primero abre una imagen.")
            return False
        return True


class FileHandler:
    """Maneja operaciones de archivo"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
    
    def abrir_imagen(self, lbl_imagen_original):
        """Abre una imagen desde un diálogo de archivo"""
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Archivos de imagen", "*.jpg *.png *.jpeg *.bmp *.gif")]
        )
        if not ruta:
            return

        try:
            imagen_original = Image.open(ruta).convert("RGB")
            self.image_manager.set_original_image(imagen_original)
            self.image_manager.mostrar_imagen(imagen_original, lbl_imagen_original)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen: {e}")
    
    def guardar_imagen(self):
        """Guarda la imagen modificada"""
        if not self.image_manager.verificar_imagen(self.image_manager.get_modified_image()):
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png"), ("BMP", "*.bmp")]
        )
        if not ruta:
            return

        try:
            self.image_manager.get_modified_image().save(ruta)
            messagebox.showinfo("Éxito", f"Imagen guardada en: {ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la imagen: {e}")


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


class ColorSpaceProcessor:
    """Procesa conversiones entre espacios de color"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
    
    def _procesar_espacio_color(self, procesamiento_func, lbl_imagen_modificada):
        """Función genérica para procesamiento de espacios de color"""
        if not self.image_manager.verificar_imagen():
            return
        
        try:
            im = self.image_manager.normalizar_imagen(self.image_manager.get_original_image())
            resultado = procesamiento_func(im)
            img_pil = self.image_manager.pasar_a_pil(resultado)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, lbl_imagen_modificada)
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la imagen: {e}")
    
    def mostrar_canales_yiq(self, label_widget, canales_seleccionados):
        """Muestra los canales YIQ seleccionados"""
        def procesar_yiq(im):
            yiq = conv.rgb_a_yiq(im)
            yiq = conv.verificar_rangos_yiq(yiq)
            
            normalizadores = {
                "Y": lambda y: y,
                "I": lambda i: (i + 0.5957) / (2 * 0.5957),
                "Q": lambda q: (q + 0.5226) / (2 * 0.5226) 
            }
            
            canales_activos = [c for c, sel in canales_seleccionados.items() if sel]
            
            if not canales_activos:
                return np.zeros(im.shape[:2])
            
            if len(canales_activos) == 1:
                canal = canales_activos[0]
                canal_idx = ["Y", "I", "Q"].index(canal)
                return normalizadores[canal](yiq[:, :, canal_idx])
            
            # Múltiples canales
            imagen_compuesta = np.zeros(im.shape[:2])
            for canal in canales_activos:
                canal_idx = ["Y", "I", "Q"].index(canal)
                imagen_compuesta += normalizadores[canal](yiq[:, :, canal_idx])
            
            return imagen_compuesta / len(canales_activos)
        
        self._procesar_espacio_color(procesar_yiq, label_widget)
    
    def mostrar_canales_rgb(self, label_widget, canales_seleccionados):
        """Muestra los canales RGB seleccionados"""
        def procesar_rgb(im):
            canales_activos = [c for c, sel in canales_seleccionados.items() if sel]
            
            if not canales_activos:
                return np.zeros(im.shape)
            
            if len(canales_activos) == 1:
                canal_idx = ["R", "G", "B"].index(canales_activos[0])
                return im[:, :, canal_idx]
            
            # Múltiples canales
            imagen_compuesta = np.zeros_like(im)
            for canal in canales_activos:
                canal_idx = ["R", "G", "B"].index(canal)
                imagen_compuesta[:, :, canal_idx] = im[:, :, canal_idx]
            
            return imagen_compuesta
        
        self._procesar_espacio_color(procesar_rgb, label_widget)
    
    def convertir_yiq_a_rgb(self, label_widget):
        """Convierte una imagen de YIQ a RGB"""
        def convertir(im):
            yiq = conv.rgb_a_yiq(im)
            yiq = conv.verificar_rangos_yiq(yiq)
            return conv.yiq_a_rgb(yiq)
        
        self._procesar_espacio_color(convertir, label_widget)
    
    def mostrar_yiq_en_rgb(self, label_widget, canales_seleccionados):
        """Muestra los canales YIQ en formato RGB"""
        def procesar_yiq_rgb(im):
            yiq = conv.rgb_a_yiq(im)
            yiq = conv.verificar_rangos_yiq(yiq)
            
            imagen_rgb = np.zeros(im.shape)
            
            if canales_seleccionados["Y"]:
                imagen_rgb[:, :, 0] = yiq[:, :, 0]
            if canales_seleccionados["I"]:
                imagen_rgb[:, :, 1] = (yiq[:, :, 1] + 0.5957) / (2 * 0.5957)
            if canales_seleccionados["Q"]:
                imagen_rgb[:, :, 2] = (yiq[:, :, 2] + 0.5226) / (2 * 0.5226)
            
            return imagen_rgb
        
        self._procesar_espacio_color(procesar_yiq_rgb, label_widget)


# Instancias globales para compatibilidad
image_manager = ImageManager()
file_handler = FileHandler(image_manager)
image_processor = ImageProcessor(image_manager)
color_processor = ColorSpaceProcessor(image_manager)

# Funciones de interfaz (mantienen la misma firma)
def abrir_imagen(lbl_imagen_original):
    file_handler.abrir_imagen(lbl_imagen_original)

def guardar_imagen():
    file_handler.guardar_imagen()

def verificar_imagen(imagen=None):
    return image_manager.verificar_imagen(imagen)

def invertir_colores(lbl_imagen_modificada):
    image_processor.invertir_colores(lbl_imagen_modificada)

def procesar_ojos(lbl_imagen_modificada):
    image_processor.procesar_ojos(lbl_imagen_modificada)

def mostrar_imagen(img, label_widget):
    return image_manager.mostrar_imagen(img, label_widget)

def mostrar_canales_yiq(label_widget, canales_seleccionados):
    color_processor.mostrar_canales_yiq(label_widget, canales_seleccionados)

def mostrar_canales_rgb(label_widget, canales_seleccionados):
    color_processor.mostrar_canales_rgb(label_widget, canales_seleccionados)

def mostrar_yiq_en_rgb(label_widget, canales_seleccionados):
    color_processor.mostrar_yiq_en_rgb(label_widget, canales_seleccionados)

def convertir_yiq_a_rgb(label_widget):
    color_processor.convertir_yiq_a_rgb(label_widget)

def normalizar_imagen(img):
    return image_manager.normalizar_imagen(img)

def pasar_a_pil(img):
    return image_manager.pasar_a_pil(img)