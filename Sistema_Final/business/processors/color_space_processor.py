from tkinter import messagebox
import numpy as np
import business.services.color_conversion_service as conv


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
            img_pil = self.image_manager.pasar_a_pil(resultado * 255.0)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, lbl_imagen_modificada)
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la imagen: {e}")
    
    def mostrar_canales_yiq(self, label_widget, canales_seleccionados):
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
                canal_idx = ["Y", "I", "Q"].index(canales_activos[0])
                return normalizadores[canales_activos[0]](yiq[:, :, canal_idx])
            imagen_compuesta = np.zeros(im.shape[:2])
            for canal in canales_activos:
                canal_idx = ["Y", "I", "Q"].index(canal)
                imagen_compuesta += normalizadores[canal](yiq[:, :, canal_idx])
            return imagen_compuesta / len(canales_activos)
        self._procesar_espacio_color(procesar_yiq, label_widget)
    
    def mostrar_canales_rgb(self, label_widget, canales_seleccionados):
        def procesar_rgb(im):
            canales_activos = [c for c, sel in canales_seleccionados.items() if sel]
            if not canales_activos:
                return np.zeros(im.shape)
            if len(canales_activos) == 1:
                idx = ["R", "G", "B"].index(canales_activos[0])
                return im[:, :, idx]
            imagen_compuesta = np.zeros_like(im)
            for canal in canales_activos:
                idx = ["R", "G", "B"].index(canal)
                imagen_compuesta[:, :, idx] = im[:, :, idx]
            return imagen_compuesta
        self._procesar_espacio_color(procesar_rgb, label_widget)
    
    def convertir_yiq_a_rgb(self, label_widget):
        def convertir(im):
            yiq = conv.rgb_a_yiq(im)
            yiq = conv.verificar_rangos_yiq(yiq)
            return conv.yiq_a_rgb(yiq)
        self._procesar_espacio_color(convertir, label_widget)
    
    def mostrar_yiq_en_rgb(self, label_widget, canales_seleccionados):
        def procesar_yiq_rgb(im):
            yiq = conv.rgb_a_yiq(im)
            yiq = conv.verificar_rangos_yiq(yiq)
            imagen_rgb = np.zeros(im.shape)
            if canales_seleccionados.get("Y", False):
                imagen_rgb[:, :, 0] = yiq[:, :, 0]
            if canales_seleccionados.get("I", False):
                imagen_rgb[:, :, 1] = (yiq[:, :, 1] + 0.5957) / (2 * 0.5957)
            if canales_seleccionados.get("Q", False):
                imagen_rgb[:, :, 2] = (yiq[:, :, 2] + 0.5226) / (2 * 0.5226)
            return imagen_rgb
        self._procesar_espacio_color(procesar_yiq_rgb, label_widget)
