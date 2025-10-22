#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR System - Main Entry Point
Versión simplificada con 3 archivos
"""

import sys
import locale
import cv2

# ========================================
# CONFIGURACIÓN GLOBAL
# ========================================

# Detectar encoding del sistema
try:
    system_encoding = locale.getpreferredencoding()
    EMOJI_SUPPORT = True
except:
    system_encoding = 'utf-8'
    EMOJI_SUPPORT = False

# Configurar safe_print
if not EMOJI_SUPPORT:
    def safe_print(*args, **kwargs):
        new_args = []
        for arg in args:
            if isinstance(arg, str):
                arg = (arg
                       .replace('✅', '[OK]')
                       .replace('❌', '[ERROR]')
                       .replace('⚠️', '[ADVERTENCIA]')
                       .replace('🔍', '[BUSCAR]')
                       .replace('🎯', '[OBJETIVO]')
                       .replace('✨', '[MEJORA]')
                       .replace('🚀', '[RAPIDO]')
                       .replace('📊', '[GRAFICO]')
                       .replace('⚡', '[VELOCIDAD]')
                       .replace('📁', '[ARCHIVO]')
                       .replace('🔄', '[ACTUALIZAR]')
                       .replace('👁️', '[VISUALIZAR]')
                       .replace('📏', '[MEDIDA]')
                       .replace('📍', '[UBICACION]')
                       .replace('📸', '[CAPTURA]')
                       .replace('🕐', '[TIEMPO]')
                       .replace('📈', '[ESTADISTICA]')
                       .replace('⏱️', '[CRONOMETRO]')
                       .replace('🔧', '[CONFIGURACION]')
                       .replace('🚪', '[SALIR]')
                       .replace('💾', '[GUARDAR]')
                       .replace('📋', '[LISTA]')
                       .replace('👋', '[SALUDO]')
                       .replace('🎮', '[CONTROL]')
                       .replace('⏹️', '[DETENER]')
                       .replace('▶️', '[REPRODUCIR]')
                       .replace('⏸️', '[PAUSA]')
                       .replace('🛑', '[DETENER]')
                       .replace('ℹ️', '[INFO]'))
            new_args.append(arg)
        print(*new_args, **kwargs)
else:
    safe_print = print

# Configuración Tesseract
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Región de captura predefinida
REGION_CAPTURA = (704, 902, 746, 927) # No pantalla completa 1
#REGION_CAPTURA = (688, 904, 742, 932) # No pantalla completa con signo
#REGION_CAPTURA = (690, 912, 706, 918) # No pantalla completa solo signo
#REGION_CAPTURA = (650, 950, 698, 980) # Pantalla completa

USAR_REGION_PREDEFINIDA = True


def check_dependencies():
    """Verificar que todas las dependencias estén disponibles"""
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
        version = pytesseract.get_tesseract_version()
        safe_print(f"[OK] Tesseract OCR detectado: v{version}\n")
        return True
    except Exception as e:
        safe_print("[ERROR] Tesseract OCR no está instalado o no se encuentra en el PATH")
        safe_print("\nInstrucciones de instalación:")
        safe_print("  Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        safe_print("  macOS: brew install tesseract")
        safe_print("  Linux: sudo apt install tesseract-ocr")
        return False

    try:
        import pyautogui
        from PIL import ImageGrab
        return True
    except ImportError:
        safe_print("[ERROR] Faltan dependencias para captura de pantalla")
        safe_print("\nEjecuta: pip install pyautogui pillow")
        return False


def main():
    """Función principal"""
    safe_print("Iniciando OCR System - Reconocimiento Inteligente")
    safe_print("Versión simplificada de 3 archivos")

    # Verificar compatibilidad
    safe_print("Verificando compatibilidad...")
    if EMOJI_SUPPORT:
        safe_print("Modo emojis: ACTIVADO")
    else:
        safe_print("Modo compatible: Usando texto alternativo")

    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)

    # Importar módulos después de verificar dependencias
    from modes import MenuManager

    # Iniciar sistema
    menu_manager = MenuManager()
    menu_manager.run()


if __name__ == "__main__":
    main()