"""
Script para extraer las clases de menú de Interfaz.py a archivos separados
"""

import re

# Leer el archivo Interfaz.py
with open('Interfaz.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Definir los menús a extraer y sus archivos de destino
menus = [
    ('ColorSpaceMenu', 'presentation/menus/color_space_menu.py'),
    ('PixelArithmeticMenu', 'presentation/menus/pixel_arithmetic_menu.py'),
    ('LuminanceMenu', 'presentation/menus/luminance_menu.py'),
    ('ConvolutionMenu', 'presentation/menus/convolution_menu.py'),
    ('MorphologyMenu', 'presentation/menus/morphology_menu.py'),
    ('SegmentationMenu', 'presentation/menus/segmentation_menu.py'),
]

# Imports comunes para todos los menús
common_imports = """import customtkinter as ctk
from tkinter import messagebox
"""

# Extraer cada clase de menú
for class_name, output_file in menus:
    # Buscar la clase en el contenido
    pattern = rf'class {class_name}:.*?(?=\n\nclass |\n# ----|$)'
    match = re.search(pattern, content, re.DOTALL)
    
    if match:
        class_code = match.group(0)
        
        # Crear el archivo con imports y la clase
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(common_imports)
            f.write('\n# Color constants\n')
            f.write('COLORS = {\n')
            f.write('    "primary": "#2563eb",\n')
            f.write('    "secondary": "#7c3aed",\n')
            f.write('    "success": "#10b981",\n')
            f.write('    "warning": "#f59e0b",\n')
            f.write('    "danger": "#ef4444",\n')
            f.write('    "dark": "#1f2937",\n')
            f.write('    "light": "#f3f4f6",\n')
            f.write('    "accent": "#06b6d4",\n')
            f.write('    "hover_primary": "#1d4ed8",\n')
            f.write('    "hover_success": "#059669"\n')
            f.write('}\n\n')
            f.write(class_code)
        
        print(f"Extraído: {class_name} -> {output_file}")
    else:
        print(f"No se encontró: {class_name}")

print("\n¡Extracción completada!")
