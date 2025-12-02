import customtkinter as ctk
from tkinter import messagebox
import funciones_interfaz_new as fi

# Color constants
COLORS = {
    "primary": "#2563eb",
    "secondary": "#7c3aed",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "dark": "#1f2937",
    "light": "#f3f4f6",
    "accent": "#06b6d4",
    "hover_primary": "#1d4ed8",
    "hover_success": "#059669"
}

class MorphologyMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        self.var_operacion = ctk.StringVar(value="Erosión")
        self.var_kernel_size = ctk.StringVar(value="3")
        
        self.crear_widgets()
    
    def crear_widgets(self):
        ctk.CTkLabel(self.frame_menu, text="🔷 Morfología",
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Botón cargar imagen
        btn_load = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen",
                                command=self.cargar_imagen,
                                fg_color=COLORS["primary"], hover_color=COLORS["hover_primary"])
        btn_load.pack(pady=5, fill="x", padx=10)
        
        # Selector de Operación
        ctk.CTkLabel(self.frame_menu, text="Operación Morfológica:").pack(pady=(10,0))
        operaciones = [
            "Erosión", "Dilatación", "Apertura", "Cierre",
            "Gradiente Morfológico", "Borde Externo", "Borde Interno", "Mediana"
        ]
        combo_op = ctk.CTkOptionMenu(self.frame_menu,
                                     values=operaciones,
                                     variable=self.var_operacion)
        combo_op.pack(pady=5, fill="x", padx=10)
        
        # Selector de Tamaño de Kernel
        ctk.CTkLabel(self.frame_menu, text="Tamaño Kernel:").pack(pady=(10,0))
        combo_kernel = ctk.CTkOptionMenu(self.frame_menu,
                                         values=["3", "5", "7", "9"],
                                         variable=self.var_kernel_size)
        combo_kernel.pack(pady=5, fill="x", padx=10)
        
        # Botón aplicar
        btn_apply = ctk.CTkButton(self.frame_menu, text="✨ Aplicar Operación",
                                 command=self.aplicar_operacion,
                                 fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_apply.pack(pady=10, fill="x", padx=10)
        
        # Botón copiar
        btn_copy = ctk.CTkButton(self.frame_menu, text="📋 Copiar a Original",
                                command=fi.copiar_procesada_a_original,
                                fg_color=COLORS["accent"])
        btn_copy.pack(pady=5, fill="x", padx=10)
        
        # Botón guardar
        btn_save = ctk.CTkButton(self.frame_menu, text="💾 Guardar Imagen Modificada",
                                command=fi.guardar_imagen,
                                fg_color=COLORS["warning"])
        btn_save.pack(pady=5, fill="x", padx=10)
    
    def cargar_imagen(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("original"))
    
    def aplicar_operacion(self):
        labels = self.display.get_labels()
        operacion = self.var_operacion.get()
        kernel_size = int(self.var_kernel_size.get())
        fi.aplicar_morfologia(operacion, kernel_size, labels.get("processed"))
    
    def mostrar(self):
        self.display.set_mode("single")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()


# Continúa en la siguiente parte...
# Parte 3 - Menú Segmentación y Aplicación Principal
