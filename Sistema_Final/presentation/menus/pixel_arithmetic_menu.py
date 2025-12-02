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

class PixelArithmeticMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        self.var_operation = ctk.StringVar(value="Cuasi suma RGB (clamp)")
        self.crear_widgets()
    
    def crear_widgets(self):
        ctk.CTkLabel(self.frame_menu, text="🔢 Aritmética de Píxeles",
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Botones de carga
        btn_load1 = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen 1",
                                 command=self.cargar_imagen1,
                                 fg_color=COLORS["primary"], hover_color=COLORS["hover_primary"])
        btn_load1.pack(pady=5, fill="x", padx=10)
        
        btn_load2 = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen 2",
                                 command=self.cargar_imagen2,
                                 fg_color=COLORS["secondary"])
        btn_load2.pack(pady=5, fill="x", padx=10)
        
        # Selector de operación
        ctk.CTkLabel(self.frame_menu, text="Operación:").pack(pady=(10,0))
        operations = [
            "Cuasi suma RGB (clamp)",
            "Cuasi resta RGB (clamp)",
            "Cuasi suma YIQ (clamp)",
            "If Darker",
            "If Lighter"
        ]
        combo = ctk.CTkOptionMenu(self.frame_menu, values=operations,
                                  variable=self.var_operation)
        combo.pack(pady=5, fill="x", padx=10)
        
        # Botón aplicar
        btn_apply = ctk.CTkButton(self.frame_menu, text="✨ Aplicar Operación",
                                 command=self.aplicar_operacion,
                                 fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_apply.pack(pady=10, fill="x", padx=10)
        
        # Botón guardar
        btn_save = ctk.CTkButton(self.frame_menu, text="💾 Guardar Imagen Modificada",
                                command=fi.guardar_imagen,
                                fg_color=COLORS["warning"])
        btn_save.pack(pady=5, fill="x", padx=10)
    
    def cargar_imagen1(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("img1"))
    
    def cargar_imagen2(self):
        labels = self.display.get_labels()
        fi.cargar_imagen_secundaria(labels.get("img2"))
    
    def aplicar_operacion(self):
        labels = self.display.get_labels()
        operation = self.var_operation.get()
        
        ops = {
            "Cuasi suma RGB (clamp)": fi.cuasi_suma_rgb_clamp,
            "Cuasi resta RGB (clamp)": fi.cuasi_resta_rgb_clamp,
            "Cuasi suma YIQ (clamp)": fi.sum_yiq_clamp,
            "If Darker": fi.if_darker,
            "If Lighter": fi.if_lighter
        }
        
        func = ops.get(operation)
        if func:
            func(fi.image_manager, labels.get("result"))
    
    def mostrar(self):
        self.display.set_mode("dual")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()

