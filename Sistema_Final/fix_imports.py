"""
Script to fix imports in all menu files to use funciones_interfaz_new
"""

import os
import re

menu_files = [
    'presentation/menus/color_space_menu.py',
    'presentation/menus/pixel_arithmetic_menu.py',
    'presentation/menus/luminance_menu.py',
    'presentation/menus/convolution_menu.py',
    'presentation/menus/morphology_menu.py',
    'presentation/menus/segmentation_menu.py',
]

for menu_file in menu_files:
    if not os.path.exists(menu_file):
        print(f"Archivo no encontrado: {menu_file}")
        continue
    
    with open(menu_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add import for funciones_interfaz_new at the beginning
    if 'import funciones_interfaz' not in content:
        # Find where to insert (after other imports)
        import_section_end = content.find('\n\n# Color constants')
        if import_section_end == -1:
            import_section_end = content.find('\n\nCOLORS')
        
        if import_section_end != -1:
            new_content = (
                content[:import_section_end] +
                '\nimport funciones_interfaz_new as fi' +
                content[import_section_end:]
            )
            
            with open(menu_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"✓ Actualizado: {menu_file}")
        else:
            print(f"⚠ No se pudo actualizar: {menu_file}")
    else:
        print(f"- Ya actualizado: {menu_file}")

print("\n¡Actualización de imports completada!")
