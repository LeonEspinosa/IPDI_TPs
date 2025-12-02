# Sistema_Final - Arquitectura Refactorizada

## 📁 Estructura del Proyecto

El sistema ha sido refactorizado siguiendo una **arquitectura de 3 capas** para mejorar la mantenibilidad, escalabilidad y organización del código.

```
Sistema_Final/
├── Interfaz_new.py                 # ⭐ Punto de entrada principal (refactorizado)
├── funciones_interfaz_new.py       # 🔗 Módulo de integración entre capas
│
├── presentation/                   # 🎨 CAPA DE PRESENTACIÓN
│   ├── components/
│   │   └── image_display.py        # Sistema de visualización dinámica
│   └── menus/
│       ├── color_space_menu.py     # Menú de espacios cromáticos
│       ├── pixel_arithmetic_menu.py # Menú de aritmética de píxeles
│       ├── luminance_menu.py       # Menú de luminancia
│       ├── convolution_menu.py     # Menú de convolución
│       ├── morphology_menu.py      # Menú de morfología
│       └── segmentation_menu.py    # Menú de segmentación
│
├── business/                       # 💼 CAPA DE LÓGICA DE NEGOCIO
│   ├── processors/
│   │   ├── image_processor.py      # Procesamiento general de imágenes
│   │   ├── color_space_processor.py # Conversiones de espacios de color
│   │   ├── convolution_processor.py # Filtros de convolución
│   │   ├── morphology_processor.py  # Operaciones morfológicas
│   │   └── segmentation_processor.py # Segmentación de imágenes
│   ├── services/
│   │   ├── color_conversion_service.py    # Conversiones RGB/YIQ
│   │   ├── image_operations_service.py    # Operaciones sobre imágenes
│   │   ├── pixel_arithmetic_service.py    # Aritmética de píxeles
│   │   └── eye_segmentation_service.py    # Segmentación de ojos
│   ├── procesamiento_por_convolucion.py
│   ├── Procesamiento_Morfologico.py
│   └── Procesamiento_Segmentacion.py
│
└── data/                           # 💾 CAPA DE DATOS
    └── managers/
        ├── image_manager.py        # Gestión del estado de imágenes
        └── file_handler.py         # Operaciones de archivo (abrir/guardar)
```

## 🚀 Cómo Usar

### Ejecutar la Aplicación

```bash
python Interfaz_new.py
```

### Archivos Antiguos (Mantener por compatibilidad)

- `Interfaz.py` - Versión original monolítica (863 líneas)
- `funciones_interfaz.py` - Módulo original de funciones (699 líneas)

**Nota:** Los archivos antiguos se mantienen temporalmente para referencia, pero la versión refactorizada es la recomendada.

## 🏗️ Arquitectura de 3 Capas

### 1. Capa de Presentación (`presentation/`)
- **Responsabilidad:** Interfaz de usuario y visualización
- **Componentes:**
  - `DynamicImageDisplay`: Gestiona la visualización dinámica (modo single/dual)
  - 6 Menús especializados: Cada menú es independiente y modular

### 2. Capa de Lógica de Negocio (`business/`)
- **Responsabilidad:** Procesamiento y transformación de imágenes
- **Procesadores:** Clases que aplican transformaciones específicas
- **Servicios:** Funciones auxiliares y conversiones

### 3. Capa de Datos (`data/`)
- **Responsabilidad:** Gestión del estado y persistencia
- **Managers:**
  - `ImageManager`: Almacena y gestiona imágenes (original, modificada, secundaria)
  - `FileHandler`: Maneja operaciones de E/S de archivos

## 🔗 Módulo de Integración

`funciones_interfaz_new.py` actúa como **fachada** que:
- Conecta las 3 capas
- Proporciona una API simple para la capa de presentación
- Mantiene instancias globales de managers y processors

## ✨ Beneficios de la Refactorización

1. **Mantenibilidad:** Código organizado en módulos pequeños y especializados
2. **Escalabilidad:** Fácil agregar nuevos menús o procesadores
3. **Testabilidad:** Cada capa puede probarse independientemente
4. **Legibilidad:** Archivo principal reducido de 863 a ~180 líneas
5. **Reutilización:** Componentes pueden usarse en otros proyectos

## 📊 Comparación

| Aspecto | Antes | Después |
|---------|-------|---------|
| Archivo principal | 863 líneas | 180 líneas |
| Archivos totales | 2 grandes | 20+ modulares |
| Separación de responsabilidades | ❌ | ✅ |
| Facilidad de mantenimiento | Baja | Alta |
| Facilidad para agregar features | Difícil | Fácil |

## 🔧 Próximos Pasos

- [ ] Probar todas las funcionalidades
- [ ] Eliminar archivos antiguos una vez verificado
- [ ] Agregar tests unitarios para cada capa
- [ ] Documentar API de cada módulo
