"""
Script de prueba para diagnosticar el problema de signatura
"""
import sys
import numpy as np
from PIL import Image
import cv2

# Importar el procesador
from business.Procesamiento_Descriptores import ShapeDescriptorProcessor

def test_signature():
    print("=" * 60)
    print("TEST DE SIGNATURA - DIAGNÓSTICO")
    print("=" * 60)
    
    # Crear una imagen de prueba simple (cuadrado blanco sobre fondo negro)
    test_img = np.zeros((200, 200), dtype=np.uint8)
    cv2.rectangle(test_img, (50, 50), (150, 150), 255, -1)
    
    print("\n1. Imagen de prueba creada: cuadrado 100x100")
    
    # Convertir a PIL
    pil_img = Image.fromarray(test_img)
    print("2. Convertida a PIL")
    
    # Crear procesador
    processor = ShapeDescriptorProcessor()
    print("3. Procesador creado")
    
    # Cargar imagen
    if not processor.load_binary_image(pil_img):
        print("❌ ERROR: No se pudo cargar la imagen")
        return
    print("4. Imagen cargada en el procesador")
    
    # Generar esqueleto
    processor.generate_skeleton()
    print("5. Esqueleto generado")
    
    # Analizar
    results = processor.analyze_shape(pixels_per_unit=1.0, unit_name="px", min_area=10.0)
    print(f"6. Análisis completado: {len(results)} objetos encontrados")
    
    if len(results) == 0:
        print("❌ ERROR: No se encontraron objetos")
        return
    
    # Mostrar info del primer objeto
    obj = results[0]
    print(f"\n--- OBJETO 1 ---")
    print(f"ID: {obj['id']}")
    print(f"Área: {obj['metrics']['Area (px)']} px²")
    print(f"Perímetro: {obj['metrics']['Perim L2 (px)']} px")
    
    # Verificar signatura
    angles = obj['boundary']['signature_angles']
    distances = obj['boundary']['signature_distances']
    print(f"\nSignatura:")
    print(f"  - Ángulos: {len(angles)} puntos")
    print(f"  - Distancias: {len(distances)} puntos")
    
    if len(angles) > 0:
        print(f"  - Rango ángulos: [{np.min(angles):.2f}, {np.max(angles):.2f}]")
        print(f"  - Rango distancias: [{np.min(distances):.2f}, {np.max(distances):.2f}]")
    
    # Intentar generar el gráfico
    print("\n7. Intentando generar gráfico de signatura...")
    try:
        img_plot = processor.get_signature_plot_image(0)
        
        if img_plot is None:
            print("❌ ERROR: get_signature_plot_image retornó None")
        else:
            print(f"✅ ÉXITO: Gráfico generado")
            print(f"   - Tipo: {type(img_plot)}")
            print(f"   - Shape: {img_plot.shape}")
            print(f"   - Dtype: {img_plot.dtype}")
            
            # Guardar para inspección
            cv2.imwrite("test_signature_output.png", img_plot)
            print(f"   - Guardado en: test_signature_output.png")
            
    except Exception as e:
        print(f"❌ ERROR al generar gráfico:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("FIN DEL TEST")
    print("=" * 60)

if __name__ == "__main__":
    test_signature()
