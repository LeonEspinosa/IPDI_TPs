import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import funciones_interfaz as fi  

# --------------------------------------
# Gestión de checkboxes
# --------------------------------------
class CheckboxManager:
    def __init__(self):
        self.checkboxes_yiq = {}
        self.checkboxes_rgb = {}
        self.canales_seleccionados_yiq = {"Y": False, "I": False, "Q": False}
        self.canales_seleccionados_rgb = {"R": False, "G": False, "B": False}

    def crear_checkboxes_yiq(self, parent_frame):
        lbl_titulo = ctk.CTkLabel(parent_frame, text="Seleccionar canales YIQ:")
        lbl_titulo.pack(pady=(5,10))
        for canal in ["Y","I","Q"]:
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(parent_frame, text=canal, variable=var,
                                  command=lambda c=canal: self.actualizar_canal_seleccionado_yiq(c))
            cb.pack(anchor="w", padx=10)
            self.checkboxes_yiq[canal] = var

    def crear_checkboxes_rgb(self, parent_frame):
        lbl_titulo = ctk.CTkLabel(parent_frame, text="Seleccionar canales RGB:")
        lbl_titulo.pack(pady=(5,10))
        for canal in ["R","G","B"]:
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(parent_frame, text=canal, variable=var,
                                  command=lambda c=canal: self.actualizar_canal_seleccionado_rgb(c))
            cb.pack(anchor="w", padx=10)
            self.checkboxes_rgb[canal] = var

    def actualizar_canal_seleccionado_yiq(self, canal):
        self.canales_seleccionados_yiq[canal] = self.checkboxes_yiq[canal].get()
        fi.mostrar_canales_yiq(self.lbl_imagen_modificada, self.canales_seleccionados_yiq)

    def actualizar_canal_seleccionado_rgb(self, canal):
        self.canales_seleccionados_rgb[canal] = self.checkboxes_rgb[canal].get()
        fi.mostrar_canales_rgb(self.lbl_imagen_modificada, self.canales_seleccionados_rgb)

    def set_label_referencia(self, label):
        self.lbl_imagen_modificada = label

# --------------------------------------
# Gestión de menú y botones
# --------------------------------------
class MenuManager:
    def __init__(self, parent_frame, checkbox_manager):
        self.parent_frame = parent_frame
        self.checkbox_manager = checkbox_manager

        # Frames checkboxes
        self.frame_checkboxes_yiq = ctk.CTkFrame(parent_frame)
        self.frame_checkboxes_rgb = ctk.CTkFrame(parent_frame)
        self.frame_conversion_yiq_a_rgb = ctk.CTkFrame(parent_frame)

        # Operaciones de imagen
        self.opciones_imagen = {
            "Subir imagen": fi.abrir_imagen,
            "Guardar Imagen": fi.guardar_imagen
        }

        # Modificar imagen
        self.opciones_modificar = {
            "Invertir Colores": fi.invertir_colores,
            "Segmentar ojos": fi.procesar_ojos,
            "Mostrar RGB": lambda lbl: None,
            "Cambio a YIQ": lambda lbl: None
        }

        # Aritmética de pixeles
        self.opciones_aritmeticade_pixeles = {
            "Cuasi suma RGB (clamp)": fi.cuasi_suma_rgb_clamp,
            "Cuasi resta RGB (clamp)": fi.cuasi_resta_rgb_clamp,
            "Cuasi suma YIQ (clamp)": fi.sum_yiq_clamp,
            "If Darker": fi.if_darker,
            "if Lighter": fi.if_lighter
        }

    # --- Menús ---
    def crear_menu_imagen(self, lbl_original):
        menu = ctk.CTkOptionMenu(
            self.parent_frame,
            values=list(self.opciones_imagen.keys()),
            command=lambda opcion: self.opciones_imagen[opcion](lbl_original)
        )
        menu.set("Imagen")
        menu.pack(pady=10, fill="x")
        return menu

    def crear_menu_opciones(self, lbl_modificada):
        menu = ctk.CTkOptionMenu(
            self.parent_frame,
            values=list(self.opciones_modificar.keys()),
            command=lambda opcion: (
                self.toggle_checkboxes(opcion),
                self.opciones_modificar.get(opcion, lambda x: None)(lbl_modificada)
            )
        )
        menu.set("Opciones de Imagen")
        menu.pack(pady=10, fill="x")
        return menu

    def toggle_checkboxes(self, opcion):
        self.frame_checkboxes_yiq.pack_forget()
        self.frame_checkboxes_rgb.pack_forget()
        self.frame_conversion_yiq_a_rgb.pack_forget()
        if opcion == "Mostrar RGB":
            self.frame_checkboxes_rgb.pack(pady=10, fill="x")
        elif opcion == "Cambio a YIQ":
            self.frame_checkboxes_yiq.pack(pady=10, fill="x")
            self.frame_conversion_yiq_a_rgb.pack(pady=10, fill="x")

    # --- Botón aritmética de píxeles ---
    def crear_boton_subir_segunda_imagen(self, lbl_secundaria):
        btn = ctk.CTkButton(
            self.parent_frame,
            text="Subir segunda imagen",
            command=lambda: fi.cargar_imagen_secundaria(lbl_secundaria)
        )
        btn.pack(pady=10, fill="x")
        return btn

    def crear_menu_aritmetica(self, lbl_original, lbl_secundaria, lbl_resultado):
        menu = ctk.CTkOptionMenu(
            self.parent_frame,
            values=list(self.opciones_aritmeticade_pixeles.keys()),
            command=lambda opcion: self.ejecutar_aritmetica(opcion, lbl_original, lbl_secundaria, lbl_resultado)
        )
        menu.set("Aritmetica de Pixeles")
        menu.pack(pady=10, fill="x")
        return menu

    def ejecutar_aritmetica(self, opcion, lbl_original, lbl_secundaria, lbl_resultado):
        if not fi.image_manager.get_original_image():
            messagebox.showwarning("Error","Primero carga la imagen original.")
            return
        if not fi.image_manager.get_secondary_image():
            messagebox.showwarning("Error","Primero sube la segunda imagen usando el botón.")
            return
        func = self.opciones_aritmeticade_pixeles.get(opcion, lambda *args: None)
        func(fi.image_manager, lbl_resultado)


# --------------------------------------
# Visualización de imágenes
# --------------------------------------
class ImageViewer:
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.frame_imagenes = ctk.CTkFrame(parent_frame)
        self.frame_imagenes.pack(expand=True, fill="both", padx=10, pady=10)

    def crear_labels_imagen(self):
        frame_superior = ctk.CTkFrame(self.frame_imagenes)
        frame_superior.pack(side="top", fill="x", pady=10)

        lbl_original = ctk.CTkLabel(frame_superior, text="Imagen Original")
        lbl_original.pack(side="left", padx=30)

        lbl_secundaria = ctk.CTkLabel(frame_superior, text="Imagen Secundaria")
        lbl_secundaria.pack(side="right", padx=30)

        frame_inferior = ctk.CTkFrame(self.frame_imagenes)
        frame_inferior.pack(side="bottom", fill="x", pady=10)

        lbl_resultado = ctk.CTkLabel(frame_inferior, text="Resultado")
        lbl_resultado.pack(pady=30)

        return lbl_original, lbl_secundaria, lbl_resultado

# --------------------------------------
# Aplicación principal
# --------------------------------------
class MainApplication:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.ventana = ctk.CTk()
        self.ventana.title("Gestor de Imágenes IPDI-Grupo 8")
        self.ventana.geometry("1600x900")

        self.frame_menu = ctk.CTkFrame(self.ventana, width=200)
        self.frame_menu.pack(side="left", fill="y", padx=5, pady=5)

        self.checkbox_manager = CheckboxManager()
        self.menu_manager = MenuManager(self.frame_menu, self.checkbox_manager)
        self.image_viewer = ImageViewer(self.ventana)

        self.crear_interfaz()

    def crear_interfaz(self):
        self.lbl_imagen_original, self.lbl_imagen_secundaria, self.lbl_imagen_modificada = self.image_viewer.crear_labels_imagen()

        # Checkboxes
        self.checkbox_manager.set_label_referencia(self.lbl_imagen_modificada)
        self.checkbox_manager.crear_checkboxes_yiq(self.menu_manager.frame_checkboxes_yiq)
        self.checkbox_manager.crear_checkboxes_rgb(self.menu_manager.frame_checkboxes_rgb)

        # Menús
        self.menu_manager.crear_menu_imagen(self.lbl_imagen_original)
        self.menu_manager.crear_menu_opciones(self.lbl_imagen_modificada)
        self.menu_manager.crear_boton_subir_segunda_imagen(self.lbl_imagen_secundaria)
        self.menu_manager.crear_menu_aritmetica(self.lbl_imagen_original, self.lbl_imagen_secundaria, self.lbl_imagen_modificada)

        # Botón salir
        btn_salir = ctk.CTkButton(self.frame_menu, text="Salir", command=self.ventana.destroy)
        btn_salir.pack(side="bottom", pady=20, fill="x")

    def run(self):
        self.ventana.mainloop()

# --------------------------------------
# Inicio
# --------------------------------------
if __name__ == "__main__":
    app = MainApplication()
    app.run()
