import customtkinter as ctk


class DynamicImageDisplay:
    """Gestiona la visualización dinámica de imágenes según el contexto del menú"""
    
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.current_mode = None
        
        # Frames para diferentes modos
        self.frame_single = None  # 1 imagen original + 1 procesada
        self.frame_dual = None    # 2 imágenes + 1 resultado
        
        # Labels de imagen
        self.lbl_original = None
        self.lbl_secondary = None
        self.lbl_processed = None
        
        self.crear_frames()
    
    def crear_frames(self):
        # Frame para modo single (2 columnas)
        self.frame_single = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        
        frame_single_top = ctk.CTkFrame(self.frame_single, fg_color="transparent")
        frame_single_top.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Original
        frame_orig = ctk.CTkFrame(frame_single_top)
        frame_orig.pack(side="left", fill="both", expand=True, padx=5)
        ctk.CTkLabel(frame_orig, text="📷 Imagen Original", font=("Arial", 14, "bold")).pack(pady=5)
        self.lbl_original_single = ctk.CTkLabel(frame_orig, text="")
        self.lbl_original_single.pack(pady=10, fill="both", expand=True)
        
        # Procesada
        frame_proc = ctk.CTkFrame(frame_single_top)
        frame_proc.pack(side="right", fill="both", expand=True, padx=5)
        ctk.CTkLabel(frame_proc, text="✨ Imagen Procesada", font=("Arial", 14, "bold")).pack(pady=5)
        self.lbl_processed_single = ctk.CTkLabel(frame_proc, text="")
        self.lbl_processed_single.pack(pady=10, fill="both", expand=True)
        
        # Panel de Datos (Inferior)
        frame_single_bottom = ctk.CTkFrame(self.frame_single, fg_color="transparent")
        frame_single_bottom.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        ctk.CTkLabel(frame_single_bottom, text="📊 Datos / Métricas", font=("Arial", 12, "bold")).pack(anchor="w", padx=5)
        
        self.lbl_data_single = ctk.CTkLabel(frame_single_bottom, text="", 
                                           anchor="nw", justify="left",
                                           font=("Consolas", 11),
                                           fg_color=("gray90", "gray20"),
                                           corner_radius=6)
        self.lbl_data_single.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Frame para modo dual (3 paneles)
        self.frame_dual = ctk.CTkFrame(self.parent_frame, fg_color="transparent")
        
        frame_dual_top = ctk.CTkFrame(self.frame_dual, fg_color="transparent")
        frame_dual_top.pack(fill="both", expand=True, padx=10, pady=(10, 5))
        
        # Imagen 1
        frame_img1 = ctk.CTkFrame(frame_dual_top)
        frame_img1.pack(side="left", fill="both", expand=True, padx=5)
        ctk.CTkLabel(frame_img1, text="📷 Imagen 1", font=("Arial", 14, "bold")).pack(pady=5)
        self.lbl_img1 = ctk.CTkLabel(frame_img1, text="")
        self.lbl_img1.pack(pady=10, fill="both", expand=True)
        
        # Imagen 2
        frame_img2 = ctk.CTkFrame(frame_dual_top)
        frame_img2.pack(side="right", fill="both", expand=True, padx=5)
        ctk.CTkLabel(frame_img2, text="📷 Imagen 2", font=("Arial", 14, "bold")).pack(pady=5)
        self.lbl_img2 = ctk.CTkLabel(frame_img2, text="")
        self.lbl_img2.pack(pady=10, fill="both", expand=True)
        
        # Resultado
        frame_dual_bottom = ctk.CTkFrame(self.frame_dual, fg_color="transparent")
        frame_dual_bottom.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        frame_result = ctk.CTkFrame(frame_dual_bottom)
        frame_result.pack(fill="both", expand=True, padx=5)
        ctk.CTkLabel(frame_result, text="✨ Resultado", font=("Arial", 14, "bold")).pack(pady=5)
        self.lbl_result = ctk.CTkLabel(frame_result, text="")
        self.lbl_result.pack(pady=10, fill="both", expand=True)
    
    def set_mode(self, mode):
        """Cambia el modo de visualización: 'single' o 'dual'"""
        if self.current_mode == mode:
            return
        
        self.current_mode = mode
        
        # Ocultar ambos frames
        self.frame_single.pack_forget()
        self.frame_dual.pack_forget()
        
        # Mostrar el frame correspondiente
        if mode == "single":
            self.frame_single.pack(fill="both", expand=True)
        elif mode == "dual":
            self.frame_dual.pack(fill="both", expand=True)
    
    def get_labels(self):
        """Retorna los labels según el modo actual"""
        if self.current_mode == "single":
            return {
                "original": self.lbl_original_single,
                "processed": self.lbl_processed_single,
                "data": self.lbl_data_single
            }
        elif self.current_mode == "dual":
            return {
                "img1": self.lbl_img1,
                "img2": self.lbl_img2,
                "result": self.lbl_result
            }
        return {}
