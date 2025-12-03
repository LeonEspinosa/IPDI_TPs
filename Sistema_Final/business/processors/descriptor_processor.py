from tkinter import messagebox
import business.Procesamiento_Descriptores as pd


class DescriptorProcessor:
    """Procesador de descriptores de forma para la capa de integración"""
    
    def __init__(self, image_manager):
        self.image_manager = image_manager
        self.processor = pd.ShapeDescriptorProcessor()
        self.current_results = []
        self.pixels_per_unit = 1.0
        self.unit_name = "px"
    
    def analizar_descriptores(self, min_area=50.0):
        """Analiza descriptores de la imagen actual"""
        if not self.image_manager.verificar_imagen():
            return None
        
        try:
            img = self.image_manager.get_original_image()
            
            # Cargar imagen binaria
            if not self.processor.load_binary_image(img):
                messagebox.showerror("Error", "No se pudo cargar la imagen")
                return None
            
            # Generar esqueleto
            self.processor.generate_skeleton()
            
            # Analizar
            results = self.processor.analyze_shape(
                pixels_per_unit=self.pixels_per_unit,
                unit_name=self.unit_name,
                min_area=min_area
            )
            
            self.current_results = results
            return results
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al analizar descriptores: {e}")
            return None
    
    def set_calibration(self, pixels_per_unit: float, unit_name: str):
        """Establece la calibración"""
        self.pixels_per_unit = pixels_per_unit
        self.unit_name = unit_name
        
    def set_polygon_epsilon(self, factor: float):
        """Establece el factor epsilon para aproximación poligonal"""
        self.processor.polygon_epsilon_factor = factor
    
    def toggle_layer(self, layer_name: str, enabled: bool):
        """Activa/desactiva una capa de visualización"""
        if layer_name in self.processor.visualization_layers:
            self.processor.visualization_layers[layer_name] = enabled
    
    def generar_visualizacion(self, label_widget, show_ids=False):
        """Genera y muestra la visualización con capas activas"""
        if not self.current_results:
            return
        
        try:
            # Obtener imagen base
            img = self.image_manager.get_original_image()
            img_array = self.image_manager.normalizar_imagen(img) * 255
            img_array = img_array.astype('uint8')
            
            # Generar visualización
            vis_img = self.processor.generate_visualization(img_array, self.current_results, show_ids=show_ids)
            
            # Convertir y mostrar
            img_pil = self.image_manager.pasar_a_pil(vis_img)
            self.image_manager.set_modified_image(img_pil)
            self.image_manager.mostrar_imagen(img_pil, label_widget)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generando visualización: {e}")
