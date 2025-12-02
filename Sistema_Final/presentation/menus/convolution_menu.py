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

class ConvolutionMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        self.var_tipo_filtro = ctk.StringVar(value="Pasabajos")
        self.var_subtipo = ctk.StringVar(value="Plano")
        self.var_param1 = ctk.StringVar(value="3")
        self.var_param2 = ctk.StringVar(value="0.4")
        
        self.crear_widgets()
    
    def crear_widgets(self):
        ctk.CTkLabel(self.frame_menu, text="🔲 Convolución",
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Botón cargar imagen
        btn_load = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen",
                                command=self.cargar_imagen,
                                fg_color=COLORS["primary"], hover_color=COLORS["hover_primary"])
        btn_load.pack(pady=5, fill="x", padx=10)
        
        # Selector de Categoría
        ctk.CTkLabel(self.frame_menu, text="Tipo de Filtro:").pack(pady=(10,0))
        combo_cat = ctk.CTkOptionMenu(self.frame_menu,
                                      values=["Pasabajos", "Bordes", "Frecuencia"],
                                      variable=self.var_tipo_filtro,
                                      command=self.actualizar_opciones)
        combo_cat.pack(pady=5, fill="x", padx=10)
        
        # Selector de Subtipo
        self.lbl_sub = ctk.CTkLabel(self.frame_menu, text="Subtipo:")
        self.lbl_sub.pack(pady=(5,0))
        self.combo_sub = ctk.CTkOptionMenu(self.frame_menu,
                                          variable=self.var_subtipo,
                                          command=self.actualizar_subtipo)
        self.combo_sub.pack(pady=5, fill="x", padx=10)
        
        # Parámetro 1
        self.lbl_p1 = ctk.CTkLabel(self.frame_menu, text="Tamaño Kernel:")
        self.lbl_p1.pack(pady=(5,0))
        self.combo_p1 = ctk.CTkOptionMenu(self.frame_menu, variable=self.var_param1)
        self.combo_p1.pack(pady=5, fill="x", padx=10)
        
        # Parámetro 2
        self.frame_p2 = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        self.lbl_p2 = ctk.CTkLabel(self.frame_p2, text="Fc High:")
        self.lbl_p2.pack(pady=(5,0))
        self.entry_p2 = ctk.CTkEntry(self.frame_p2, textvariable=self.var_param2)
        self.entry_p2.pack(pady=5)
        
        # Botón aplicar
        btn_apply = ctk.CTkButton(self.frame_menu, text="✨ Aplicar Filtro",
                                 command=self.aplicar_filtro,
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
        
        self.actualizar_opciones("Pasabajos")
    
    def cargar_imagen(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("original"))
    
    def actualizar_opciones(self, categoria):
        self.frame_p2.pack_forget()
        
        if categoria == "Pasabajos":
            self.combo_sub.configure(values=["Plano", "Bartlett", "Gaussiano"])
            self.var_subtipo.set("Plano")
            self.lbl_p1.configure(text="Tamaño Kernel:")
            self.combo_p1.configure(values=["3", "5", "7", "9", "15"])
            self.var_param1.set("3")
        elif categoria == "Bordes":
            self.combo_sub.configure(values=["Laplaciano", "Sobel"])
            self.var_subtipo.set("Laplaciano")
            self.lbl_p1.configure(text="Variante/Orientación:")
            self.combo_p1.configure(values=["v4", "v8"])
            self.var_param1.set("v4")
        elif categoria == "Frecuencia":
            self.combo_sub.configure(values=["Pasaaltos", "Pasabanda"])
            self.var_subtipo.set("Pasaaltos")
            self.lbl_p1.configure(text="Frecuencia Corte (Fc):")
            self.combo_p1.configure(values=["0.1", "0.2", "0.3", "0.4"])
            self.var_param1.set("0.2")
    
    def actualizar_subtipo(self, subtipo):
        if subtipo == "Sobel":
            self.lbl_p1.configure(text="Dirección:")
            self.combo_p1.configure(values=["N", "S", "E", "W", "NE", "NW", "SE", "SW"])
            self.var_param1.set("N")
        elif subtipo == "Laplaciano":
            self.lbl_p1.configure(text="Variante:")
            self.combo_p1.configure(values=["v4", "v8"])
            self.var_param1.set("v4")
    
    def aplicar_filtro(self):
        labels = self.display.get_labels()
        cat = self.var_tipo_filtro.get()
        sub = self.var_subtipo.get()
        p1 = self.var_param1.get()
        
        if cat == "Pasabajos":
            fi.aplicar_filtro_pasabajos(sub, p1, labels.get("processed"))
        elif cat == "Bordes":
            if sub == "Sobel" and p1 in ["v4", "v8"]:
                p1 = "N"
            fi.aplicar_filtro_bordes(sub, p1, labels.get("processed"))
        elif cat == "Frecuencia":
            p2 = self.var_param2.get()
            fi.aplicar_filtro_frecuencia(sub, p1, p2, labels.get("processed"))
    
    def mostrar(self):
        self.display.set_mode("single")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()

