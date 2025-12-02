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

class SegmentationMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        self.var_categoria = ctk.StringVar(value="Binarización")
        self.var_metodo_binarizacion = ctk.StringVar(value="50% Threshold")
        self.var_metodo_bordes = ctk.StringVar(value="Laplaciano")
        self.var_kernel_bordes = ctk.StringVar(value="3")
        self.var_tolerance = ctk.StringVar(value="20")
        self.seed_point = None
        
        self.crear_widgets()
    
    def crear_widgets(self):
        ctk.CTkLabel(self.frame_menu, text="✂️ Segmentación",
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Botón cargar imagen
        btn_load = ctk.CTkButton(self.frame_menu, text="📁 Subir Imagen",
                                command=self.cargar_imagen,
                                fg_color=COLORS["primary"], hover_color=COLORS["hover_primary"])
        btn_load.pack(pady=5, fill="x", padx=10)
        
        # Selector de Categoría
        ctk.CTkLabel(self.frame_menu, text="Categoría:").pack(pady=(10,0))
        combo_cat = ctk.CTkOptionMenu(self.frame_menu,
                                      values=["Binarización", "Detección de Bordes", "Magic Wand"],
                                      variable=self.var_categoria,
                                      command=self.actualizar_opciones)
        combo_cat.pack(pady=5, fill="x", padx=10)
        
        # Frame para opciones de Binarización
        self.frame_binarizacion = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        ctk.CTkLabel(self.frame_binarizacion, text="Método:").pack(pady=(5,0))
        combo_bin = ctk.CTkOptionMenu(self.frame_binarizacion,
                                      values=["50% Threshold", "Bimodal", "Otsu"],
                                      variable=self.var_metodo_binarizacion)
        combo_bin.pack(pady=5, fill="x", padx=10)
        btn_aplicar_bin = ctk.CTkButton(self.frame_binarizacion, text="✨ Aplicar Binarización",
                                       command=self.aplicar_binarizacion,
                                       fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_aplicar_bin.pack(pady=10, fill="x", padx=10)
        
        # Frame para opciones de Bordes
        self.frame_bordes = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        ctk.CTkLabel(self.frame_bordes, text="Método:").pack(pady=(5,0))
        combo_bord = ctk.CTkOptionMenu(self.frame_bordes,
                                       values=["Laplaciano", "Morfológico", "Marching Squares"],
                                       variable=self.var_metodo_bordes)
        combo_bord.pack(pady=5, fill="x", padx=10)
        
        ctk.CTkLabel(self.frame_bordes, text="Tamaño Kernel (Morfológico):").pack(pady=(5,0))
        combo_kern = ctk.CTkOptionMenu(self.frame_bordes,
                                       values=["3", "5", "7", "9"],
                                       variable=self.var_kernel_bordes)
        combo_kern.pack(pady=5, fill="x", padx=10)
        
        btn_aplicar_bord = ctk.CTkButton(self.frame_bordes, text="✨ Aplicar Detección",
                                        command=self.aplicar_bordes,
                                        fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_aplicar_bord.pack(pady=10, fill="x", padx=10)
        
        # Frame para Magic Wand
        self.frame_magic = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        ctk.CTkLabel(self.frame_magic,
                    text="Haz clic en la imagen\npara seleccionar punto",
                    justify="center").pack(pady=(5,0))
        
        ctk.CTkLabel(self.frame_magic, text="Tolerancia:").pack(pady=(10,0))
        entry_tol = ctk.CTkEntry(self.frame_magic, textvariable=self.var_tolerance, width=100)
        entry_tol.pack(pady=5)
        
        btn_activar = ctk.CTkButton(self.frame_magic, text="🎯 Activar Selección",
                                   command=self.activar_seleccion_punto,
                                   fg_color=COLORS["warning"])
        btn_activar.pack(pady=5, fill="x", padx=10)
        
        self.lbl_punto = ctk.CTkLabel(self.frame_magic, text="Punto: No seleccionado")
        self.lbl_punto.pack(pady=5)
        
        btn_aplicar_magic = ctk.CTkButton(self.frame_magic, text="✨ Aplicar Magic Wand",
                                         command=self.aplicar_magic_wand,
                                         fg_color=COLORS["success"], hover_color=COLORS["hover_success"])
        btn_aplicar_magic.pack(pady=10, fill="x", padx=10)
        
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
        
        self.actualizar_opciones("Binarización")
    
    def cargar_imagen(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("original"))
    
    def actualizar_opciones(self, categoria):
        self.frame_binarizacion.pack_forget()
        self.frame_bordes.pack_forget()
        self.frame_magic.pack_forget()
        
        if categoria == "Binarización":
            self.frame_binarizacion.pack(pady=10, fill="x")
        elif categoria == "Detección de Bordes":
            self.frame_bordes.pack(pady=10, fill="x")
        elif categoria == "Magic Wand":
            self.frame_magic.pack(pady=10, fill="x")
    
    def aplicar_binarizacion(self):
        labels = self.display.get_labels()
        metodo = self.var_metodo_binarizacion.get()
        fi.aplicar_segmentacion(metodo, None, labels.get("processed"))
    
    def aplicar_bordes(self):
        labels = self.display.get_labels()
        metodo = self.var_metodo_bordes.get()
        kernel_size = int(self.var_kernel_bordes.get()) if metodo == "Morfológico" else None
        fi.aplicar_segmentacion(metodo, kernel_size, labels.get("processed"))
    
    def activar_seleccion_punto(self):
        labels = self.display.get_labels()
        messagebox.showinfo("Selección de Punto",
                          "Haz clic en la imagen original para seleccionar el punto semilla.")
        labels.get("processed").bind("<Button-1>", self.on_image_click)
    
    def on_image_click(self, event):
        self.seed_point = (event.x, event.y)
        self.lbl_punto.configure(text=f"Punto: ({event.x}, {event.y})")
        labels = self.display.get_labels()
        labels.get("processed").unbind("<Button-1>")
    
    def aplicar_magic_wand(self):
        if self.seed_point is None:
            messagebox.showwarning("Advertencia", "Primero selecciona un punto en la imagen.")
            return
        
        try:
            labels = self.display.get_labels()
            tolerance = int(self.var_tolerance.get())
            fi.aplicar_magic_wand(self.seed_point, tolerance, labels.get("processed"))
        except ValueError:
            messagebox.showerror("Error", "La tolerancia debe ser un número entero.")
    
    def mostrar(self):
        self.display.set_mode("single")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()

