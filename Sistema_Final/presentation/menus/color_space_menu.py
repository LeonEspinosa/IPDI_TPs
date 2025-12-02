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

class ColorSpaceMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        # Variables
        self.var_operation = ctk.StringVar(value="Mostrar RGB")
        self.checkboxes_rgb = {}
        self.checkboxes_yiq = {}
        self.canales_rgb = {"R": False, "G": False, "B": False}
        self.canales_yiq = {"Y": False, "I": False, "Q": False}
        
        self.crear_widgets()
    
    def crear_widgets(self):
        ctk.CTkLabel(self.frame_menu, text="🎨 Espacios Cromáticos", 
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Botón cargar imagen
        btn_load = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen",
                                command=self.cargar_imagen,
                                fg_color=COLORS["primary"], hover_color=COLORS["hover_primary"])
        btn_load.pack(pady=5, fill="x", padx=10)
        
        # Selector de operación
        ctk.CTkLabel(self.frame_menu, text="Operación:").pack(pady=(10,0))
        operations = ["Mostrar RGB", "Cambio a YIQ", "Invertir Colores"]
        combo = ctk.CTkOptionMenu(self.frame_menu, values=operations,
                                  variable=self.var_operation,
                                  command=self.actualizar_opciones)
        combo.pack(pady=5, fill="x", padx=10)
        
        # Frame para checkboxes RGB
        self.frame_rgb = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        ctk.CTkLabel(self.frame_rgb, text="Canales RGB:").pack(pady=5)
        for canal in ["R", "G", "B"]:
            var = ctk.BooleanVar()
            cb = ctk.CTkCheckBox(self.frame_rgb, text=canal, variable=var,
                                command=lambda c=canal: self.toggle_rgb(c))
            cb.pack(anchor="w", padx=20)
            self.checkboxes_rgb[canal] = var
        
        # Frame para checkboxes YIQ
        self.frame_yiq = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        ctk.CTkLabel(self.frame_yiq, text="Canales YIQ:").pack(pady=5)
        for canal in ["Y", "I", "Q"]:
            var = ctk.BooleanVar()
            cb = ctk.CTkCheckBox(self.frame_yiq, text=canal, variable=var,
                                command=lambda c=canal: self.toggle_yiq(c))
            cb.pack(anchor="w", padx=20)
            self.checkboxes_yiq[canal] = var
        
        # Botón aplicar
        btn_apply = ctk.CTkButton(self.frame_menu, text="✨ Aplicar",
                                 command=self.aplicar_operacion,
                                 fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_apply.pack(pady=10, fill="x", padx=10)
        
        # Botón guardar
        btn_save = ctk.CTkButton(self.frame_menu, text="💾 Guardar Imagen Modificada",
                                command=fi.guardar_imagen,
                                fg_color=COLORS["warning"])
        btn_save.pack(pady=5, fill="x", padx=10)
    
    def cargar_imagen(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("original"))
    
    def actualizar_opciones(self, operation):
        self.frame_rgb.pack_forget()
        self.frame_yiq.pack_forget()
        
        if operation == "Mostrar RGB":
            self.frame_rgb.pack(pady=10, fill="x")
        elif operation == "Cambio a YIQ":
            self.frame_yiq.pack(pady=10, fill="x")
    
    def toggle_rgb(self, canal):
        self.canales_rgb[canal] = self.checkboxes_rgb[canal].get()
    
    def toggle_yiq(self, canal):
        self.canales_yiq[canal] = self.checkboxes_yiq[canal].get()
    
    def aplicar_operacion(self):
        labels = self.display.get_labels()
        operation = self.var_operation.get()
        
        if operation == "Mostrar RGB":
            fi.mostrar_canales_rgb(labels.get("processed"), self.canales_rgb)
        elif operation == "Cambio a YIQ":
            fi.mostrar_canales_yiq(labels.get("processed"), self.canales_yiq)
        elif operation == "Invertir Colores":
            fi.invertir_colores(labels.get("processed"))
    
    def mostrar(self):
        self.display.set_mode("single")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()

