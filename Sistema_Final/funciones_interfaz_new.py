"""
Integration module that connects all 3 layers:
- Data Layer (managers)
- Business Layer (processors, services)
- Presentation Layer (UI components)
"""

from tkinter import messagebox

# Data Layer
from data.managers.image_manager import ImageManager
from data.managers.file_handler import FileHandler

# Business Layer - Processors
from business.processors.image_processor import ImageProcessor
from business.processors.color_space_processor import ColorSpaceProcessor
from business.processors.convolution_processor import ConvolutionProcessor
from business.processors.morphology_processor import MorphologyProcessor
from business.processors.segmentation_processor import SegmentationProcessor

# Business Layer - Services
import business.services.pixel_arithmetic_service as pixel_arithmetic


# -------------------------------
# Global Instances
# -------------------------------
image_manager = ImageManager()
file_handler = FileHandler(image_manager)
image_processor = ImageProcessor(image_manager)
color_processor = ColorSpaceProcessor(image_manager)
convolution_processor = ConvolutionProcessor(image_manager)
morphology_processor = MorphologyProcessor(image_manager)
segmentation_processor = SegmentationProcessor(image_manager)


# -------------------------------
# Data Layer Functions
# -------------------------------
def abrir_imagen(lbl_imagen_original):
    file_handler.abrir_imagen(lbl_imagen_original)

def cargar_imagen_secundaria(lbl_imagen_secundaria):
    file_handler.cargar_imagen_secundaria(lbl_imagen_secundaria)

def guardar_imagen():
    file_handler.guardar_imagen()

def verificar_imagen(imagen=None):
    return image_manager.verificar_imagen(imagen)

def mostrar_imagen(img, label_widget):
    return image_manager.mostrar_imagen(img, label_widget)

def normalizar_imagen(img):
    return image_manager.normalizar_imagen(img)

def pasar_a_pil(img):
    return image_manager.pasar_a_pil(img)


# -------------------------------
# Image Processing Functions
# -------------------------------
def invertir_colores(lbl_imagen_modificada):
    image_processor.invertir_colores(lbl_imagen_modificada)

def procesar_ojos(lbl_imagen_modificada):
    image_processor.procesar_ojos(lbl_imagen_modificada)


# -------------------------------
# Color Space Processing Functions
# -------------------------------
def mostrar_canales_yiq(label_widget, canales_seleccionados):
    color_processor.mostrar_canales_yiq(label_widget, canales_seleccionados)

def mostrar_canales_rgb(label_widget, canales_seleccionados):
    color_processor.mostrar_canales_rgb(label_widget, canales_seleccionados)

def mostrar_yiq_en_rgb(label_widget, canales_seleccionados):
    color_processor.mostrar_yiq_en_rgb(label_widget, canales_seleccionados)

def convertir_yiq_a_rgb(label_widget):
    color_processor.convertir_yiq_a_rgb(label_widget)


# -------------------------------
# Convolution Processing Functions
# -------------------------------
def aplicar_filtro_pasabajos(tipo, size, lbl):
    convolution_processor.aplicar_pasabajos(tipo, size, lbl)

def aplicar_filtro_bordes(tipo, param, lbl):
    convolution_processor.aplicar_bordes(tipo, param, lbl)

def aplicar_filtro_frecuencia(tipo, fc1, fc2, lbl):
    convolution_processor.aplicar_frecuencia(tipo, fc1, fc2, lbl)


# -------------------------------
# Morphology Processing Functions
# -------------------------------
def aplicar_morfologia(operacion, kernel_size, lbl):
    ops = {
        "Erosión": morphology_processor.aplicar_erosion,
        "Dilatación": morphology_processor.aplicar_dilatacion,
        "Apertura": morphology_processor.aplicar_apertura,
        "Cierre": morphology_processor.aplicar_cierre,
        "Gradiente Morfológico": morphology_processor.aplicar_gradiente,
        "Borde Externo": morphology_processor.aplicar_borde_externo,
        "Borde Interno": morphology_processor.aplicar_borde_interno,
        "Mediana": morphology_processor.aplicar_mediana
    }
    func = ops.get(operacion)
    if func:
        func(kernel_size, lbl)


# -------------------------------
# Segmentation Processing Functions
# -------------------------------
def aplicar_segmentacion(operacion, param, lbl):
    """Aplica operaciones de segmentación según el tipo"""
    ops_binarizacion = {
        "50% Threshold": segmentation_processor.aplicar_binarizacion_50,
        "Bimodal": segmentation_processor.aplicar_binarizacion_bimodal,
        "Otsu": segmentation_processor.aplicar_binarizacion_otsu
    }
    
    ops_bordes = {
        "Laplaciano": segmentation_processor.aplicar_bordes_laplaciano,
        "Morfológico": lambda lbl: segmentation_processor.aplicar_bordes_morfologico(param, lbl),
        "Marching Squares": segmentation_processor.aplicar_marching_squares
    }
    
    # Intentar en binarización
    func = ops_binarizacion.get(operacion)
    if func:
        func(lbl)
        return
    
    # Intentar en bordes
    func = ops_bordes.get(operacion)
    if func:
        func(lbl)
        return

def aplicar_magic_wand(seed_point, tolerance, lbl):
    """Aplica la herramienta varita mágica"""
    segmentation_processor.aplicar_magic_wand(seed_point, tolerance, lbl)


# -------------------------------
# Pixel Arithmetic Functions
# -------------------------------
def cuasi_suma_rgb_clamp(image_manager_ref, lbl_resultado):
    pixel_arithmetic.cuasi_suma_rgb_clamp(image_manager, lbl_resultado)

def cuasi_resta_rgb_clamp(image_manager_ref, lbl_resultado):
    pixel_arithmetic.cuasi_resta_rgb_clamp(image_manager, lbl_resultado)

def sum_yiq_clamp(image_manager_ref, lbl_resultado):
    pixel_arithmetic.sum_yiq_clamp(image_manager, lbl_resultado)

def if_lighter(image_manager_ref, lbl_resultado):
    pixel_arithmetic.if_lighter(image_manager, lbl_resultado)

def if_darker(image_manager_ref, lbl_resultado):
    pixel_arithmetic.if_darker(image_manager, lbl_resultado)


# -------------------------------
# Utility Functions
# -------------------------------
def copiar_procesada_a_original():
    """Copia la imagen modificada a la original para procesamiento secuencial"""
    if image_manager.get_modified_image():
        image_manager.set_original_image(image_manager.get_modified_image())
        messagebox.showinfo("Éxito", "Imagen procesada copiada a original.")
    else:
        messagebox.showwarning("Advertencia", "No hay imagen procesada para copiar.")
