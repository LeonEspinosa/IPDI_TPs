import customtkinter as ctk
import funciones_interfaz as fi

class CheckboxManager:
    """Gestiona la creación y manejo de checkboxes para canales YIQ y RGB"""
    
    def __init__(self):
        self.checkboxes_yiq = {}
        self.checkboxes_rgb = {}
        self.canales_seleccionados_yiq = {"Y": False, "I": False, "Q": False}
        self.canales_seleccionados_rgb = {"R": False, "G": False, "B": False}
    
    def crear_checkboxes_yiq(self, parent_frame):
        """Crea checkboxes para los canales YIQ"""
        canales = ["Y", "I", "Q"]
        lbl_titulo = ctk.CTkLabel(parent_frame, text="Seleccionar canales YIQ:")
        lbl_titulo.pack(pady=(5, 10))
        
        for canal in canales:
            frame_canal = ctk.CTkFrame(parent_frame)
            frame_canal.pack(fill="x", pady=2)
            var = ctk.BooleanVar(value=False)
            checkbox = ctk.CTkCheckBox(
                frame_canal, 
                text=canal,
                variable=var,
                command=lambda c=canal: self.actualizar_canal_seleccionado_yiq(c)
            )
            checkbox.pack(side="left", padx=5)
            self.checkboxes_yiq[canal] = var
    
    def crear_checkboxes_rgb(self, parent_frame):
        """Crea checkboxes para los canales RGB"""
        canales = ["R", "G", "B"]
        lbl_titulo = ctk.CTkLabel(parent_frame, text="Seleccionar canales RGB:")
        lbl_titulo.pack(pady=(5, 10))
        
        for canal in canales:
            frame_canal = ctk.CTkFrame(parent_frame)
            frame_canal.pack(fill="x", pady=2)
            var = ctk.BooleanVar(value=False)
            checkbox = ctk.CTkCheckBox(
                frame_canal, 
                text=canal,
                variable=var,
                command=lambda c=canal: self.actualizar_canal_seleccionado_rgb(c)
            )
            checkbox.pack(side="left", padx=5)
            self.checkboxes_rgb[canal] = var
    
    def actualizar_canal_seleccionado_yiq(self, canal):
        """Actualiza el estado de los canales YIQ seleccionados"""
        self.canales_seleccionados_yiq[canal] = self.checkboxes_yiq[canal].get()
        fi.mostrar_canales_yiq(self.lbl_imagen_modificada, self.canales_seleccionados_yiq)
    
    def actualizar_canal_seleccionado_rgb(self, canal):
        """Actualiza el estado de los canales RGB seleccionados"""
        self.canales_seleccionados_rgb[canal] = self.checkboxes_rgb[canal].get()
        fi.mostrar_canales_rgb(self.lbl_imagen_modificada, self.canales_seleccionados_rgb)
    
    def set_label_referencia(self, label):
        """Establece la referencia al label de imagen modificada"""
        self.lbl_imagen_modificada = label


class MenuManager:
    """Gestiona los menús y opciones de la aplicación"""
    
    def __init__(self, parent_frame, checkbox_manager):
        self.parent_frame = parent_frame
        self.checkbox_manager = checkbox_manager
        self.frame_checkboxes_yiq = ctk.CTkFrame(parent_frame)
        self.frame_checkboxes_rgb = ctk.CTkFrame(parent_frame)
        self.frame_conversion_yiq_a_rgb = ctk.CTkFrame(parent_frame)
        
        # Configurar opciones de menú
        self.opciones_imagen = {
            "Subir imagen": fi.abrir_imagen,
            "Guardar Imagen": fi.guardar_imagen
        }
        
        self.opciones_modificar = {
            "Invertir Colores": fi.invertir_colores,
            "Segmentar ojos": fi.procesar_ojos,
            "Mostrar RGB": lambda lbl: None,    
            "Cambio a YIQ": lambda lbl: None,   
        }
    
    def crear_menu_imagen(self, label_original):
        """Crea el menú de operaciones con imágenes"""
        menu_imagen = ctk.CTkOptionMenu(
            self.parent_frame,
            values=list(self.opciones_imagen.keys()),
            command=lambda opcion: self.opciones_imagen[opcion](label_original)
        )
        menu_imagen.set("Imagen")
        menu_imagen.pack(pady=10, fill="x")
        return menu_imagen
    
    def crear_menu_opciones(self, label_modificada):
        """Crea el menú de opciones de modificación de imagen"""
        menu_opciones = ctk.CTkOptionMenu(
            self.parent_frame,
            values=list(self.opciones_modificar.keys()), 
            command=lambda opcion: (
                self.toggle_checkboxes(opcion), 
                self.opciones_modificar.get(opcion, lambda x: None)(label_modificada)
            )
        )
        menu_opciones.set("Opciones de Imagen")
        menu_opciones.pack(pady=10, fill="x")
        return menu_opciones
    
    def toggle_checkboxes(self, opcion_seleccionada):
        """Muestra u oculta los checkboxes según la opción seleccionada"""
        self.frame_checkboxes_yiq.pack_forget()
        self.frame_checkboxes_rgb.pack_forget()
        self.frame_conversion_yiq_a_rgb.pack_forget()
        
        if opcion_seleccionada == "Mostrar RGB":
            self.frame_checkboxes_rgb.pack(pady=10, fill="x")
        elif opcion_seleccionada == "Cambio a YIQ":
            self.frame_checkboxes_yiq.pack(pady=10, fill="x")
            self.frame_conversion_yiq_a_rgb.pack(pady=10, fill="x")
    
    def crear_boton_conversion_yiq_a_rgb(self, label_modificada):
        """Crea el botón para convertir YIQ a RGB"""
        btn_convertir = ctk.CTkButton(
            self.frame_conversion_yiq_a_rgb,
            text="Pasar YIQ a RGB",
            command=lambda: fi.convertir_yiq_a_rgb(label_modificada)
        )
        btn_convertir.pack(pady=10, fill="x")
        return btn_convertir


class ImageViewer:
    """Gestiona la visualización de imágenes en la interfaz"""
    
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.frame_imagenes = ctk.CTkFrame(parent_frame)
        self.frame_imagenes.pack(expand=True, fill="both", padx=10, pady=10)
    
    def crear_labels_imagen(self):
        """Crea los labels para mostrar las imágenes original y modificada"""
        lbl_imagen_original = ctk.CTkLabel(self.frame_imagenes, text="Imagen Original")
        lbl_imagen_original.pack(side="left", padx=50)

        lbl_imagen_modificada = ctk.CTkLabel(self.frame_imagenes, text="Imagen Modificada")
        lbl_imagen_modificada.pack(side="right", padx=50)
        
        return lbl_imagen_original, lbl_imagen_modificada


class MainApplication:
    """Clase principal que coordina toda la aplicación"""
    
    def __init__(self):
        # Configuración inicial de la ventana
        ctk.set_appearance_mode("red")
        ctk.set_default_color_theme("blue") 
        
        self.ventana = ctk.CTk()
        self.ventana.title("Gestor de Imagenes IPDI- Grupo 8")
        self.ventana.geometry("1600x900")
        
        # Frame izquierdo para menús
        self.frame_menu = ctk.CTkFrame(self.ventana, width=200)
        self.frame_menu.pack(side="left", fill="y", padx=5, pady=5)
        
        # Inicializar componentes
        self.checkbox_manager = CheckboxManager()
        self.menu_manager = MenuManager(self.frame_menu, self.checkbox_manager)
        self.image_viewer = ImageViewer(self.ventana)
        
        # Crear elementos de la interfaz
        self.crear_interfaz()
    
    def crear_interfaz(self):
        """Construye todos los elementos de la interfaz"""
        # Crear labels para imágenes
        self.lbl_imagen_original, self.lbl_imagen_modificada = self.image_viewer.crear_labels_imagen()
        
        # Configurar el manager de checkboxes con la referencia al label
        self.checkbox_manager.set_label_referencia(self.lbl_imagen_modificada)
        
        # Crear checkboxes
        self.checkbox_manager.crear_checkboxes_yiq(self.menu_manager.frame_checkboxes_yiq)
        self.checkbox_manager.crear_checkboxes_rgb(self.menu_manager.frame_checkboxes_rgb)
        
        # Crear menús
        self.menu_manager.crear_menu_imagen(self.lbl_imagen_original)
        self.menu_manager.crear_menu_opciones(self.lbl_imagen_modificada)
        
        # Crear botón de conversión
        self.menu_manager.crear_boton_conversion_yiq_a_rgb(self.lbl_imagen_modificada)
        
        # Botón de salir
        btn_salir = ctk.CTkButton(self.frame_menu, text="Salir", command=self.ventana.destroy)
        btn_salir.pack(side="bottom", pady=20, fill="x")
    
    def run(self):
        """Ejecuta la aplicación"""
        self.ventana.mainloop()


# Punto de entrada de la aplicación
if __name__ == "__main__":
    app = MainApplication()
    app.run()