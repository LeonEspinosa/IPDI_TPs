from tkinter import messagebox
from PIL import Image
import numpy as np
import business.services.image_operations_service as mf


def _redimensionar_segunda_al_original(img1, img2):
    """Redimensiona la segunda imagen al tamaño de la primera."""
    if img1.size != img2.size:
        img2 = img2.resize(img1.size, Image.Resampling.LANCZOS)
    return img2


def cuasi_suma_rgb_clamp(image_manager, lbl_resultado):
    """Suma dos imágenes (RGB) y muestra el resultado"""
    if not image_manager.get_original_image() or not image_manager.get_secondary_image():
        messagebox.showwarning("Error", "Primero carga ambas imágenes.")
        return

    img1 = image_manager.get_original_image()
    img2 = _redimensionar_segunda_al_original(img1, image_manager.get_secondary_image())

    arr1 = np.array(img1)
    arr2 = np.array(img2)
    
    resultado = mf.sum_rgb(arr1, arr2, method="mean")  # valores 0-255
    if resultado.max() <= 1.0:
        resultado = resultado * 255.0

    img_pil = image_manager.pasar_a_pil(resultado)
    image_manager.set_modified_image(img_pil)
    image_manager.mostrar_imagen(img_pil, lbl_resultado)


def cuasi_resta_rgb_clamp(image_manager, lbl_resultado):
    """Resta dos imágenes (RGB) y muestra el resultado"""
    if not image_manager.get_original_image() or not image_manager.get_secondary_image():
        messagebox.showwarning("Error", "Primero carga ambas imágenes.")
        return

    img1 = image_manager.get_original_image()
    img2 = _redimensionar_segunda_al_original(img1, image_manager.get_secondary_image())

    arr1 = np.array(img1)
    arr2 = np.array(img2)
    
    resultado = mf.diff_rgb(arr1, arr2, method="mean")
    if resultado.max() <= 1.0:
        resultado = resultado * 255.0

    img_pil = image_manager.pasar_a_pil(resultado)
    image_manager.set_modified_image(img_pil)
    image_manager.mostrar_imagen(img_pil, lbl_resultado)


def sum_yiq_clamp(image_manager, lbl_resultado):
    """Suma dos imágenes (YIQ) y muestra el resultado"""
    if not image_manager.get_original_image() or not image_manager.get_secondary_image():
        messagebox.showwarning("Error", "Primero carga ambas imágenes.")
        return

    img1 = image_manager.get_original_image()
    img2 = _redimensionar_segunda_al_original(img1, image_manager.get_secondary_image())

    arr1 = np.array(img1)
    arr2 = np.array(img2)
    
    resultado = mf.sum_yiq(arr1, arr2, method="mean")
    if resultado.max() <= 1.0:
        resultado = resultado * 255.0

    img_pil = image_manager.pasar_a_pil(resultado)
    image_manager.set_modified_image(img_pil)
    image_manager.mostrar_imagen(img_pil, lbl_resultado)


def if_lighter(image_manager, lbl_resultado):
    """Selecciona el pixel más claro entre dos imágenes"""
    if not image_manager.get_original_image() or not image_manager.get_secondary_image():
        messagebox.showwarning("Error", "Primero carga ambas imágenes.")
        return

    img1 = image_manager.get_original_image()
    img2 = _redimensionar_segunda_al_original(img1, image_manager.get_secondary_image())

    arr1 = np.array(img1)
    arr2 = np.array(img2)

    resultado = mf.if_lighter(arr1, arr2)
    if resultado.max() <= 1.0:
        resultado = resultado * 255.0

    img_pil = image_manager.pasar_a_pil(resultado)
    image_manager.set_modified_image(img_pil)
    image_manager.mostrar_imagen(img_pil, lbl_resultado)


def if_darker(image_manager, lbl_resultado):
    """Selecciona el pixel más oscuro entre dos imágenes"""
    if not image_manager.get_original_image() or not image_manager.get_secondary_image():
        messagebox.showwarning("Error", "Primero carga ambas imágenes.")
        return

    img1 = image_manager.get_original_image()
    img2 = _redimensionar_segunda_al_original(img1, image_manager.get_secondary_image())

    arr1 = np.array(img1)
    arr2 = np.array(img2)

    resultado = mf.if_darker(arr1, arr2)
    if resultado.max() <= 1.0:
        resultado = resultado * 255.0

    img_pil = image_manager.pasar_a_pil(resultado)
    image_manager.set_modified_image(img_pil)
    image_manager.mostrar_imagen(img_pil, lbl_resultado)
