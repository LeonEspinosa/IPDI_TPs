import customtkinter as ctk
from tkinter import messagebox
import funciones_interfaz_new as fi
from PIL import Image, ImageTk
import cv2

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

class DescriptorMenu:
    def __init__(self, parent_frame, display_system):
        self.parent_frame = parent_frame
        self.display = display_system
        self.frame_menu = ctk.CTkFrame(parent_frame)
        
        # Variables de Estado
        self.current_mode = ctk.StringVar(value="Chaincodes")
        self.var_calibration_factor = ctk.StringVar(value="1.0")
        self.var_unit = ctk.StringVar(value="px")
        self.var_chaincode_type = ctk.StringVar(value="8-conectado")
        self.var_area_type = ctk.StringVar(value="Neta")
        self.var_obj_index = ctk.StringVar(value="1") # 1-based index for display (StringVar for CTkComboBox)
        self.var_epsilon_factor = ctk.StringVar(value="0.01") # Factor epsilon para aprox. poligonal (StringVar para Entry)
        self.var_curvature_k = ctk.StringVar(value="") # K para curvatura (vacío = auto)
        
        self.current_results = None
        self.crear_widgets()
    
    def crear_widgets(self):
        # --- TOP SECTION: CONTROLES ---
        controls_frame = ctk.CTkFrame(self.frame_menu, fg_color="transparent")
        controls_frame.pack(fill="x", padx=10, pady=5)

        # 1. Botón Cargar Imagen (Arriba, ancho completo)
        btn_load = ctk.CTkButton(controls_frame, text="📁 Cargar Imagen",
                                command=self.cargar_imagen,
                                height=40,
                                font=("Arial", 13, "bold"),
                                fg_color=COLORS["primary"])
        btn_load.pack(fill="x", pady=(0, 5))
        
        # 2. Selector de Modo (Debajo de Cargar, ancho completo)
        modes = [
            "Chaincodes", 
            "Aproximaciones Poligonales", 
            "Signatura", 
            "Esqueletonización", 
            "Curva del Contorno", 
            "Áreas", 
            "Medidas"
        ]
        self.combo_mode = ctk.CTkOptionMenu(controls_frame, values=modes,
                                           variable=self.current_mode,
                                           command=self.cambiar_modo,
                                           height=40,
                                           font=("Arial", 13))
        self.combo_mode.pack(fill="x", pady=5)
        
        # 3. Panel Dinámico (Opciones específicas)
        self.dynamic_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        self.dynamic_frame.pack(fill="x", pady=5)
        
        # 4. Botón Identificar Objetos (solo visible en modos Signatura/Curvatura)
        self.btn_identify = ctk.CTkButton(controls_frame, text="🔍 IDENTIFICAR OBJETOS",
                                         command=self.identificar_objetos,
                                         height=40,
                                         font=("Arial", 13, "bold"),
                                         fg_color=COLORS["accent"])
        # No se muestra inicialmente
        
        # 5. Botón Procesar (Grande y Visible)
        self.btn_analyze = ctk.CTkButton(controls_frame, text="✨ PROCESAR / APLICAR",
                                    command=self.analizar_descriptores,
                                    height=45,
                                    font=("Arial", 14, "bold"),
                                    fg_color=COLORS["success"])
        self.btn_analyze.pack(fill="x", pady=10)

        # 6. Botón Guardar (Siempre visible al final)
        btn_save = ctk.CTkButton(controls_frame, text="💾 Guardar Resultado",
                                command=fi.guardar_imagen,
                                height=40,
                                font=("Arial", 13, "bold"),
                                fg_color=COLORS["warning"])
        btn_save.pack(fill="x", pady=(0, 5))

        # Inicializar panel dinámico
        self.cambiar_modo("Chaincodes")

    def cambiar_modo(self, mode):
        # Limpiar panel dinámico de forma segura
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()
        
        # Forzar actualización de geometría
        self.dynamic_frame.update_idletasks()
        
        # Mostrar/ocultar botón de identificar según el modo
        if mode in ["Signatura", "Curva del Contorno"]:
            self.btn_identify.pack(fill="x", pady=5, before=self.btn_analyze)
            self.btn_analyze.configure(text=f"📊 GENERAR GRÁFICO")
        else:
            self.btn_identify.pack_forget()
            self.btn_analyze.configure(text="✨ PROCESAR / APLICAR")
            
        # Repoblar según modo con widgets MÁS GRANDES y en DROPDOWNS
        font_label = ("Arial", 12, "bold")
        font_widget = ("Arial", 12)
        
        if mode == "Chaincodes":
            # Opción vertical
            frame_opt = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_opt.pack(fill="x", pady=2)
            ctk.CTkLabel(frame_opt, text="Conectividad:", font=font_label).pack(anchor="w")
            ctk.CTkOptionMenu(frame_opt, values=["4-conectado", "8-conectado"],
                             variable=self.var_chaincode_type,
                             font=font_widget,
                             height=35,
                             command=self.actualizar_vista).pack(fill="x", pady=2)
            
        elif mode == "Aproximaciones Poligonales":
            frame_opt = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_opt.pack(fill="x", pady=2)
            
            ctk.CTkLabel(frame_opt, text="Factor Epsilon:", font=font_label).pack(anchor="w")
            
            row_eps = ctk.CTkFrame(frame_opt, fg_color="transparent")
            row_eps.pack(fill="x")
            
            # Entrada manual para epsilon
            ctk.CTkEntry(row_eps, textvariable=self.var_epsilon_factor, width=100).pack(side="left", padx=(0, 10))
            ctk.CTkButton(row_eps, text="Aplicar", width=80, command=self.aplicar_epsilon_manual).pack(side="left")

        elif mode == "Curva del Contorno":
            # Selector de objeto
            frame_sel = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_sel.pack(fill="x", pady=2)
            ctk.CTkLabel(frame_sel, text="Seleccionar Objeto (ID):", font=font_label).pack(anchor="w")
            self.spin_obj = ctk.CTkComboBox(frame_sel, values=["1"], 
                                           height=35,
                                           font=font_widget,
                                           command=self.on_object_selected)
            self.spin_obj.pack(fill="x", pady=2)
            
            # Parámetro K
            frame_k = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_k.pack(fill="x", pady=5)
            ctk.CTkLabel(frame_k, text="Parámetro K (Vecinos):", font=font_label).pack(anchor="w")
            
            row_k = ctk.CTkFrame(frame_k, fg_color="transparent")
            row_k.pack(fill="x")
            
            ctk.CTkEntry(row_k, textvariable=self.var_curvature_k, placeholder_text="Auto", width=100).pack(side="left", padx=(0, 10))
            ctk.CTkButton(row_k, text="Aplicar", width=80, command=self.actualizar_vista).pack(side="left")
            
            # Establecer valor inicial del selector
            if self.current_results:
                ids = [str(obj['id']) for obj in self.current_results]
                self.spin_obj.configure(values=ids)
                if self.var_obj_index.get() in ids:
                    self.spin_obj.set(self.var_obj_index.get())
                else:
                    self.spin_obj.set(ids[0])
                    self.var_obj_index.set(ids[0])

        elif mode == "Signatura":
            frame_sel = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_sel.pack(fill="x", pady=2)
            ctk.CTkLabel(frame_sel, text="Seleccionar Objeto (ID):", font=font_label).pack(anchor="w")
            self.spin_obj = ctk.CTkComboBox(frame_sel, values=["1"], 
                                           height=35,
                                           font=font_widget,
                                           command=self.on_object_selected)
            self.spin_obj.pack(fill="x", pady=2)
            # Establecer valor inicial
            if self.current_results:
                ids = [str(obj['id']) for obj in self.current_results]
                self.spin_obj.configure(values=ids)
                if self.var_obj_index.get() in ids:
                    self.spin_obj.set(self.var_obj_index.get())
                else:
                    self.spin_obj.set(ids[0])
                    self.var_obj_index.set(ids[0])

        elif mode == "Áreas":
            frame_opt = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_opt.pack(fill="x", pady=2)
            ctk.CTkLabel(frame_opt, text="Tipo de Área:", font=font_label).pack(anchor="w")
            # Dropdown en lugar de SegmentedButton
            ctk.CTkOptionMenu(frame_opt, 
                             values=["Convexa", "Minimax", "Círculo"],
                             variable=self.var_area_type,
                             font=font_widget,
                             height=35,
                             command=self.actualizar_vista).pack(fill="x", pady=2)
            
            if self.var_area_type.get() == "Neta":
                self.var_area_type.set("Convexa")
                                  
        elif mode == "Medidas":
            # Calibración en vertical
            frame_cal = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
            frame_cal.pack(fill="x", pady=2)
            
            ctk.CTkLabel(frame_cal, text="Calibración (Factor):", font=font_label).pack(anchor="w")
            
            row_cal = ctk.CTkFrame(frame_cal, fg_color="transparent")
            row_cal.pack(fill="x")
            
            ctk.CTkEntry(row_cal, textvariable=self.var_calibration_factor, width=80, height=35, font=font_widget).pack(side="left", padx=(0,5), expand=True, fill="x")
            ctk.CTkLabel(row_cal, text="px = 1", font=font_widget).pack(side="left", padx=5)
            ctk.CTkOptionMenu(row_cal, values=["px", "mm", "cm", "in"],
                             variable=self.var_unit, width=80, height=35, font=font_widget).pack(side="left", padx=5)
            
            ctk.CTkButton(frame_cal, text="Aplicar Calibración", height=35,
                         command=self.aplicar_calibracion, font=font_label).pack(fill="x", pady=5)
                         
        # Actualizar vista principal si hay resultados
        if self.current_results:
            self.actualizar_vista()

    def cargar_imagen(self):
        labels = self.display.get_labels()
        fi.abrir_imagen(labels.get("original"))
        # Limpiar resultados al cargar nueva imagen
        self.current_results = None
        
    def identificar_objetos(self):
        """Analiza la imagen y muestra los objetos con sus IDs"""
        if not self.current_results:
            results = fi.analizar_descriptores()
            if results:
                self.current_results = results
                # Actualizar selector de objetos
                ids = [str(obj['id']) for obj in results]
                
                if hasattr(self, 'spin_obj') and self.spin_obj.winfo_exists():
                    try:
                        self.spin_obj.configure(values=ids)
                        self.spin_obj.set(ids[0])
                        self.var_obj_index.set(ids[0])
                    except Exception:
                        pass
                
                messagebox.showinfo("Éxito", f"Se identificaron {len(results)} objetos.\nAhora selecciona un objeto y presiona GENERAR GRÁFICO.")
            else:
                messagebox.showwarning("Error", "No se detectaron objetos.")
        
        # Mostrar imagen con IDs
        self.mostrar_objetos_con_ids()
    
    def analizar_descriptores(self):
        current_mode = self.current_mode.get()
        
        # Para modos de gráficos (Signatura/Curvatura)
        if current_mode in ["Signatura", "Curva del Contorno"]:
            if not self.current_results:
                messagebox.showwarning("Advertencia", "Primero debes identificar los objetos usando el botón 🔍 IDENTIFICAR OBJETOS")
                return
            # Generar el gráfico directamente
            self.actualizar_vista()
        else:
            # Para otros modos, comportamiento normal
            results = fi.analizar_descriptores()
            if results:
                self.current_results = results
                self.actualizar_vista()
                messagebox.showinfo("Éxito", f"Se analizaron {len(results)} objetos.")
            else:
                messagebox.showwarning("Error", "No se detectaron objetos.")

    def aplicar_calibracion(self):
        try:
            factor = float(self.var_calibration_factor.get())
            unit = self.var_unit.get()
            fi.set_descriptor_calibration(factor, unit)
            self.analizar_descriptores() # Re-analizar para actualizar métricas
        except ValueError:
            messagebox.showerror("Error", "Valor inválido")
            
    def aplicar_epsilon_manual(self):
        """Aplica el valor de epsilon ingresado manualmente"""
        try:
            val = float(self.var_epsilon_factor.get())
            if val <= 0: raise ValueError
            fi.set_descriptor_epsilon(val)
            if self.current_results:
                self.analizar_descriptores()
        except ValueError:
            messagebox.showerror("Error", "Ingrese un valor numérico válido mayor a 0")

    def on_object_selected(self, selected_value):
        """Callback cuando se selecciona un objeto diferente en el dropdown"""
        # Actualizar la variable interna
        self.var_obj_index.set(selected_value)
        # Mostrar los objetos con IDs para que vea cuál está seleccionando
        if self.current_results:
            self.mostrar_objetos_con_ids()
    
    def mostrar_objetos_con_ids(self):
        """Muestra la imagen original con los IDs de los objetos identificados"""
        labels = self.display.get_labels()
        lbl_target = labels.get("processed")
        
        # Activar capa de contorno y mostrar IDs
        capas = ['contour', 'polygon', 'convex_hull', 'bbox_minimax', 'bbox_bestfit', 'min_circle', 'skeleton']
        for c in capas:
            fi.toggle_descriptor_layer(c, False)
        
        fi.toggle_descriptor_layer('contour', True)
        fi.generar_visualizacion_descriptores(lbl_target, show_ids=True)

    def actualizar_vista(self, *args):
        if not self.current_results:
            return
            
        mode = self.current_mode.get()
        # Obtener labels globales
        labels = self.display.get_labels()
        lbl_target = labels.get("processed")
        lbl_data = labels.get("data")
        
        # Inicializar texto vacío para evitar UnboundLocalError
        texto = ""
        
        # Limpiar panel de datos si no es modo Medidas
        if mode != "Medidas" and lbl_data:
            lbl_data.configure(text="")
        
        # Desactivar todas las capas primero
        capas = ['contour', 'polygon', 'convex_hull', 'bbox_minimax', 'bbox_bestfit', 'min_circle', 'skeleton']
        for c in capas:
            fi.toggle_descriptor_layer(c, False)
            
        # Lógica por modo
        if mode == "Chaincodes":
            fi.toggle_descriptor_layer('contour', True)
            fi.generar_visualizacion_descriptores(lbl_target)
            
        elif mode == "Aproximaciones Poligonales":
            fi.toggle_descriptor_layer('polygon', True)
            fi.generar_visualizacion_descriptores(lbl_target)
            
        elif mode == "Esqueletonización":
            fi.toggle_descriptor_layer('skeleton', True)
            fi.generar_visualizacion_descriptores(lbl_target)
            
        elif mode == "Áreas":
            tipo = self.var_area_type.get()
            
            # Visualización
            if tipo == "Convexa": fi.toggle_descriptor_layer('convex_hull', True)
            elif tipo == "Minimax": fi.toggle_descriptor_layer('bbox_minimax', True)
            elif tipo == "Círculo": fi.toggle_descriptor_layer('min_circle', True)
            else: fi.toggle_descriptor_layer('contour', True)
            
            # Mostrar IDs para identificar objetos
            fi.generar_visualizacion_descriptores(lbl_target, show_ids=True)
            
            # Mostrar DATOS específicos del tipo de área
            texto = ""
            for obj in self.current_results:
                texto += f"=== OBJETO {obj['id']} ===\n"
                if tipo == "Convexa":
                    texto += f"Area Convexa: {obj['metrics']['Area Convexa (px)']} px | "
                    texto += f"Perímetro Conv.: {obj['metrics']['Perim Convexo (px)']} px\n"
                    texto += f"Solidez: {obj['factors']['Solidez']} | Convexidad: {obj['factors']['Convexidad']}\n"
                elif tipo == "Minimax":
                    x, y, w, h = obj['geometry']['rect_box']
                    texto += f"BBox: x={x}, y={y}, w={w}, h={h} | Area: {w*h} px²\n"
                    texto += f"Extent: {obj['factors']['Extent']} | Elongación: {obj['factors']['Elong (BBox)']}\n"
                elif tipo == "Círculo":
                    (cx, cy), radius = obj['geometry']['min_circle']
                    import math
                    area_circ = math.pi * radius * radius
                    texto += f"Centro: ({cx}, {cy}) | Radio: {round(radius, 2)} px | Area: {round(area_circ, 2)} px²\n"
                    texto += f"Redondez: {obj['factors']['Redondez']}\n"
                texto += "-" * 50 + "\n"
            
            if lbl_data:
                lbl_data.configure(text=texto)
            
        elif mode == "Signatura":
            # Mostrar GRÁFICO generado por backend CON ID del objeto
            try:
                # El ID visual es 1-based, el índice es 0-based
                obj_id_str = self.var_obj_index.get()
                idx = int(obj_id_str) - 1
                
                # Verificar que el índice sea válido
                if idx < 0 or idx >= len(self.current_results):
                    lbl_target.configure(image=None, text=f"Índice inválido: {idx}")
                    return
                
                img_plot = fi.get_descriptor_signature_plot(idx)
                if img_plot is not None:
                    # Agregar ID del objeto en la imagen
                    img_with_id = img_plot.copy()
                    cv2.putText(img_with_id, f"Objeto ID: {obj_id_str}", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                    self.mostrar_imagen_cv(img_with_id, lbl_target)
                else:
                    lbl_target.configure(image=None, text=f"No se pudo generar el gráfico para el objeto ID{obj_id_str}")
            except Exception as e:
                print(f"Error plot signatura: {e}")
                import traceback
                traceback.print_exc()
                lbl_target.configure(image=None, text=f"Error al generar gráfico: {str(e)}")
            
        elif mode == "Curva del Contorno":
            # Mostrar GRÁFICO generado por backend CON ID del objeto
            try:
                obj_id_str = self.var_obj_index.get()
                idx = int(obj_id_str) - 1
                
                # Verificar que el índice sea válido
                if idx < 0 or idx >= len(self.current_results):
                    lbl_target.configure(image=None, text=f"Índice inválido: {idx}")
                    return
                
                img_plot = fi.get_descriptor_curvature_plot(idx)
                if img_plot is not None:
                    # Agregar ID del objeto en la imagen
                    img_with_id = img_plot.copy()
                    cv2.putText(img_with_id, f"Objeto ID: {obj_id_str}", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                    self.mostrar_imagen_cv(img_with_id, lbl_target)
                else:
                    lbl_target.configure(image=None, text=f"No se pudo generar el gráfico para el objeto ID{obj_id_str}")
            except Exception as e:
                print(f"Error plot curvatura: {e}")
                import traceback
                traceback.print_exc()
                lbl_target.configure(image=None, text=f"Error al generar gráfico: {str(e)}")
            
        elif mode == "Medidas":
            # Mostrar TABLA DE DATOS en el NUEVO PANEL INFERIOR
            texto = ""
            for obj in self.current_results:
                texto += f"=== OBJETO {obj['id']} ===\n"
                texto += f"Area: {obj['metrics']['Area (px)']} px | Perímetro: {obj['metrics']['Perim L2 (px)']} px\n"
                texto += f"Compacidad: {obj['factors']['Compacidad']} | Redondez: {obj['factors']['Redondez']}\n"
                texto += f"Excentricidad: {obj['factors']['Excentricidad']} | Curvatura Media: {obj['factors']['Curvatura Media']}\n"
                texto += f"Fiber Length: {obj['metrics']['Fiber Len (px)']} px | Width: {obj['metrics']['Fiber Width (px)']} px\n"
                
                # Medidas reales si hay calibración
                if obj['metrics'].get(f"Area ({self.var_unit.get()}²)"):
                    unit = self.var_unit.get()
                    texto += f"--- Medidas Reales ---\n"
                    texto += f"Area: {obj['metrics'][f'Area ({unit}²)']} {unit}²\n"
                    texto += f"Perímetro: {obj['metrics'][f'Perim ({unit})']} {unit}\n"
                
                texto += "-" * 50 + "\n"
            
            if lbl_data:
                lbl_data.configure(text=texto)
            
            # En el panel de imagen mostramos la imagen original con contornos E IDENTIFICADORES
            fi.toggle_descriptor_layer('contour', True)
            # Pasar show_ids=True para que se vean los números
            fi.generar_visualizacion_descriptores(lbl_target, show_ids=True)

    def mostrar_imagen_cv(self, cv_img, lbl_target):
        """Muestra una imagen OpenCV (BGR) en un label de CustomTkinter"""
        try:
            # Convertir CV2 (BGR) a RGB
            img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
            
            # Convertir a PIL
            pil_img = Image.fromarray(img_rgb)
            
            # USAR TAMAÑO FIJO para evitar crecimiento acumulativo
            # Redimensionar a un tamaño máximo fijo manteniendo aspecto
            max_width = 700
            max_height = 500
            
            # Calcular escala para ajustar
            ratio = min(max_width/pil_img.width, max_height/pil_img.height)
            new_w = int(pil_img.width * ratio)
            new_h = int(pil_img.height * ratio)
            
            pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            
            # Crear CTkImage con tamaño FIJO
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
            
            # IMPORTANTE: Guardar referencia para evitar garbage collection
            if not hasattr(self, '_image_references'):
                self._image_references = {}
            self._image_references['current_plot'] = ctk_img
            
            # Configurar label
            lbl_target.configure(image=ctk_img, text="")
            
        except Exception as e:
            print(f"Error mostrando imagen: {e}")
            import traceback
            traceback.print_exc()
            lbl_target.configure(image=None, text=f"Error mostrando imagen: {str(e)}")

    def mostrar(self):
        self.display.set_mode("single")
        self.frame_menu.pack(fill="both", expand=True, padx=5, pady=5)
    
    def ocultar(self):
        self.frame_menu.pack_forget()
