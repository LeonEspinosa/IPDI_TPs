from tkinter import filedialog, messagebox
from PIL import Image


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
            
    def cargar_imagen_secundaria(self, lbl_imagen_secundaria):
        """Carga la segunda imagen desde un diálogo"""
        ruta = filedialog.askopenfilename(title="Seleccionar segunda imagen")
        if not ruta:
            return
        try:
            img = Image.open(ruta).convert("RGB")
            self.image_manager.set_secondary_image(img)
            self.image_manager.mostrar_imagen(img, lbl_imagen_secundaria)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la segunda imagen: {e}")
    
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
