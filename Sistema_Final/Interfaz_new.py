import customtkinter as ctk

# Import presentation components
from presentation.components.image_display import DynamicImageDisplay
from presentation.menus.color_space_menu import ColorSpaceMenu
from presentation.menus.pixel_arithmetic_menu import PixelArithmeticMenu
from presentation.menus.luminance_menu import LuminanceMenu
from presentation.menus.convolution_menu import ConvolutionMenu
from presentation.menus.morphology_menu import MorphologyMenu
from presentation.menus.segmentation_menu import SegmentationMenu
from presentation.menus.descriptor_menu import DescriptorMenu

# Configuración de colores modernos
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


# --------------------------------------
# Aplicación Principal
# --------------------------------------
class ModernApplication:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.ventana = ctk.CTk()
        self.ventana.title("Gestor de Imágenes IPDI - Grupo 8")
        self.ventana.geometry("1600x900")
        
        # Frame principal con sidebar
        self.frame_sidebar = ctk.CTkFrame(self.ventana, width=250, corner_radius=0)
        self.frame_sidebar.pack(side="left", fill="y", padx=0, pady=0)
        self.frame_sidebar.pack_propagate(False)
        
        # Frame principal para contenido
        self.frame_main = ctk.CTkFrame(self.ventana, corner_radius=0)
        self.frame_main.pack(side="right", fill="both", expand=True, padx=0, pady=0)
        
        # Sistema de visualización dinámica
        self.display_system = DynamicImageDisplay(self.frame_main)
        
        # Crear menús
        self.crear_menus()
        self.crear_sidebar()
        
        # Menú activo
        self.active_menu = None
    
    def crear_menus(self):
        """Crea todas las instancias de menús"""
        self.menu_color_space = ColorSpaceMenu(self.frame_sidebar, self.display_system)
        self.menu_arithmetic = PixelArithmeticMenu(self.frame_sidebar, self.display_system)
        self.menu_luminance = LuminanceMenu(self.frame_sidebar, self.display_system)
        self.menu_convolution = ConvolutionMenu(self.frame_sidebar, self.display_system)
        self.menu_morphology = MorphologyMenu(self.frame_sidebar, self.display_system)
        self.menu_segmentation = SegmentationMenu(self.frame_sidebar, self.display_system)
        self.menu_descriptors = DescriptorMenu(self.frame_sidebar, self.display_system)
    
    def crear_sidebar(self):
        """Crea el sidebar con botones de menú"""
        # Título
        title_frame = ctk.CTkFrame(self.frame_sidebar, fg_color=COLORS["primary"], corner_radius=0)
        title_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(title_frame, text="IPDI - Grupo 8",
                    font=("Arial", 18, "bold"),
                    text_color="white").pack(pady=15)
        
        # Botones de menú
        self.btn_color_space = self.crear_boton_menu(
            "🎨 Menu Espacios Cromáticos",
            lambda: self.cambiar_menu(self.menu_color_space)
        )
        
        self.btn_arithmetic = self.crear_boton_menu(
            "🔢 Menu Aritmética de Píxeles",
            lambda: self.cambiar_menu(self.menu_arithmetic)
        )
        
        self.btn_luminance = self.crear_boton_menu(
            "💡 Menu Luminancia",
            lambda: self.cambiar_menu(self.menu_luminance)
        )
        
        self.btn_convolution = self.crear_boton_menu(
            "🔲 Menu Convolución",
            lambda: self.cambiar_menu(self.menu_convolution)
        )
        
        self.btn_morphology = self.crear_boton_menu(
            "🔷 Menu Morfología",
            lambda: self.cambiar_menu(self.menu_morphology)
        )
        
        self.btn_segmentation = self.crear_boton_menu(
            "✂️ Menu Segmentación",
            lambda: self.cambiar_menu(self.menu_segmentation)
        )
        
        self.btn_descriptors = self.crear_boton_menu(
            "📐 Menu Descriptores",
            lambda: self.cambiar_menu(self.menu_descriptors)
        )
        
        # Separador
        ctk.CTkFrame(self.frame_sidebar, height=2, fg_color=COLORS["dark"]).pack(fill="x", pady=20)
        
        # Botón salir
        btn_exit = ctk.CTkButton(
            self.frame_sidebar,
            text="❌ Salir",
            command=self.ventana.destroy,
            fg_color=COLORS["danger"],
            hover_color="#dc2626",
            height=40,
            font=("Arial", 12, "bold")
        )
        btn_exit.pack(side="bottom", pady=20, padx=10, fill="x")
    
    def crear_boton_menu(self, text, command):
        """Crea un botón de menú estilizado"""
        btn = ctk.CTkButton(
            self.frame_sidebar,
            text=text,
            command=command,
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            height=45,
            anchor="w",
            font=("Arial", 12)
        )
        btn.pack(pady=2, padx=5, fill="x")
        return btn
    
    def cambiar_menu(self, nuevo_menu):
        """Cambia el menú activo"""
        # Ocultar menú anterior
        if self.active_menu:
            self.active_menu.ocultar()
        
        # Mostrar nuevo menú
        nuevo_menu.mostrar()
        self.active_menu = nuevo_menu
    
    def run(self):
        """Inicia la aplicación"""
        self.ventana.mainloop()


# --------------------------------------
# Inicio
# --------------------------------------
if __name__ == "__main__":
    app = ModernApplication()
    app.run()
