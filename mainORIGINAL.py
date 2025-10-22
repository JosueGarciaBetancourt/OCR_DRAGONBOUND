#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script OCR para procesamiento de imágenes con números
Adaptado para ejecutarse en Python local (fuera de Colab)
Incluye captura de pantalla con interfaz gráfica mejorada
"""

import cv2
import pytesseract
import numpy as np
from collections import Counter
import time
import os
import glob
import pyautogui
from PIL import ImageGrab
import sys
import locale

# ========================================
# CONFIGURACIÓN Y DETECCIÓN DE ENCODING
# ========================================

# Detectar encoding del sistema y soporte para emojis
try:
    system_encoding = locale.getpreferredencoding()
    print(f"Encoding del sistema detectado: {system_encoding}")

    # Verificar si soporta emojis
    test_emoji = "✅"
    test_emoji.encode(system_encoding)
    EMOJI_SUPPORT = True
    print("Soporte para emojis: ACTIVADO")
except:
    system_encoding = 'utf-8'
    EMOJI_SUPPORT = False
    print("Soporte para emojis: DESACTIVADO (usando texto alternativo)")

# Configurar stdout para evitar errores de encoding
if not EMOJI_SUPPORT:
    # Función segura para imprimir que maneja emojis
    def safe_print(*args, **kwargs):
        new_args = []
        for arg in args:
            if isinstance(arg, str):
                # Reemplazar emojis por texto descriptivo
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

# Tesseract: Ajusta la ruta según tu sistema operativo
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Región de captura predefinida (x1, y1, x2, y2)
REGION_CAPTURA = (690, 902, 746, 927)

# ¿Usar región predefinida? (True = usa REGION_CAPTURA, False = selecciona manualmente)
USAR_REGION_PREDEFINIDA = True


# ========================================
# INTERFAZ GRÁFICA PROFESIONAL MEJORADA
# ========================================

def crear_ventana_menu_principal():
    """Crea una ventana de menú principal con diseño profesional mejorado"""
    # Crear ventana
    cv2.namedWindow("OCR - Reconocimiento Inteligente", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("OCR - Reconocimiento Inteligente", 900, 700)

    # Hacer ventana siempre visible
    try:
        cv2.setWindowProperty("OCR - Reconocimiento Inteligente", cv2.WND_PROP_TOPMOST, 1)
    except:
        safe_print("[INFO] No se pudo establecer ventana siempre visible")

    # Crear imagen de fondo con diseño profesional moderno
    menu_bg = np.zeros((700, 900, 3), dtype=np.uint8)

    # Fondo degradado azul oscuro profesional
    for i in range(700):
        color_val = int(15 + (i / 700) * 25)
        menu_bg[i, :] = (color_val, color_val, 45 + color_val)

    # Encabezado con efecto de brillo
    cv2.rectangle(menu_bg, (0, 0), (900, 100), (25, 25, 55), -1)
    cv2.rectangle(menu_bg, (0, 0), (900, 100), (0, 180, 255), 3)

    # Efecto de gradiente en encabezado
    for i in range(100):
        alpha = i / 100
        color = tuple(int(25 + (55 - 25) * alpha) for _ in range(3))
        cv2.line(menu_bg, (0, i), (900, i), color, 1)

    # Título principal con sombra
    texto_titulo = "OCR - RECONOCIMIENTO INTELIGENTE"
    cv2.putText(menu_bg, texto_titulo, (152, 52),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 3)
    cv2.putText(menu_bg, texto_titulo, (150, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 220, 255), 3)

    # Icono simulado mejorado
    cv2.circle(menu_bg, (60, 50), 25, (0, 200, 255), -1)
    cv2.circle(menu_bg, (60, 50), 25, (255, 255, 255), 2)
    cv2.putText(menu_bg, "AI", (50, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Panel de opciones principal con efecto 3D
    cv2.rectangle(menu_bg, (40, 120), (860, 620), (35, 35, 55), -1)
    cv2.rectangle(menu_bg, (40, 120), (860, 620), (0, 180, 255), 2)

    # Efecto de bisel en panel
    cv2.line(menu_bg, (40, 120), (860, 120), (80, 80, 120), 2)
    cv2.line(menu_bg, (40, 120), (40, 620), (80, 80, 120), 2)
    cv2.line(menu_bg, (860, 120), (860, 620), (20, 20, 40), 2)
    cv2.line(menu_bg, (40, 620), (860, 620), (20, 20, 40), 2)

    # Título del panel con icono
    titulo_panel = "SELECCIONA UN MODO DE OPERACION"
    cv2.putText(menu_bg, titulo_panel, (80, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Línea decorativa bajo el título
    cv2.line(menu_bg, (80, 165), (820, 165), (0, 180, 255), 1)

    # Opciones numeradas con diseño moderno - TEXTO CORREGIDO
    opciones = [
        "Capturar region de pantalla (seleccion manual)",
        "Captura RAPIDA con ESPACIO (region predefinida)",
        "MODO R - Presiona R para capturar region",
        "MONITOREO CONTINUO (2 segundos)"
    ]

    descripciones = [
        "Seleccion interactiva con zoom y paneo",
        "Maxima velocidad con tecla ESPACIO",
        "Captura flexible con tecla R",
        "Monitoreo automatico cada 2 segundos"
    ]

    # Posiciones y colores para las opciones (reducidas a 4)
    y_positions = [200, 280, 360, 440]  # Más espacio entre opciones
    colors = [
        (0, 255, 200),  # Azul claro
        (0, 255, 100),  # Verde
        (255, 255, 0),  # Cian
        (255, 200, 0)   # Amarillo
    ]

    for i, (opcion, desc, y_pos, color) in enumerate(zip(opciones, descripciones, y_positions, colors)):
        # Fondo de opción con efecto hover - MÁS ALTO para más texto
        cv2.rectangle(menu_bg, (60, y_pos - 35), (840, y_pos + 50), (45, 45, 65), -1)
        cv2.rectangle(menu_bg, (60, y_pos - 35), (840, y_pos + 50), color, 2)

        # Número de opción con círculo
        cv2.circle(menu_bg, (80, y_pos), 15, color, -1)
        cv2.putText(menu_bg, str(i + 1), (75, y_pos + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Texto de opción principal - FUENTE MÁS PEQUEÑA para caber mejor
        cv2.putText(menu_bg, opcion, (110, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)  # Reducido de 0.65 a 0.6

        # Descripción - FUENTE MÁS PEQUEÑA
        cv2.putText(menu_bg, desc, (110, y_pos + 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 200), 1)  # Reducido de 0.5 a 0.45

    # Pie de página con diseño profesional
    cv2.rectangle(menu_bg, (0, 630), (900, 700), (25, 25, 45), -1)
    cv2.rectangle(menu_bg, (0, 630), (900, 700), (0, 150, 255), 1)

    # Instrucciones - TEXTO CORREGIDO
    instruccion_principal = "Presiona un numero (1-4) para seleccionar opcion | ESC para salir"
    cv2.putText(menu_bg, instruccion_principal,
                (100, 660), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    # Información de desarrollo - TEXTO CORREGIDO
    info_desarrollo = "Desarrollado con OpenCV + Tesseract OCR | v1.0 Professional"
    cv2.putText(menu_bg, info_desarrollo,
                (100, 685), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 200), 1)

    return menu_bg

def mostrar_menu_principal():
    """Muestra el menú principal y espera la selección del usuario"""
    menu_bg = crear_ventana_menu_principal()
    cv2.imshow("OCR - Reconocimiento Inteligente", menu_bg)

    safe_print("OCR - RECONOCIMIENTO INTELIGENTE - INTERFAZ PROFESIONAL")
    safe_print("Caracteristicas especiales activadas correctamente")
    safe_print("\nOpciones disponibles:")
    safe_print("1. Capturar region de pantalla (seleccion manual)")
    safe_print("2. Captura RAPIDA con ESPACIO (region predefinida)")
    safe_print("3. MODO R - Presiona R para capturar region")
    safe_print("4. MONITOREO CONTINUO (2 segundos)")
    safe_print("\nSelecciona una opcion en la ventana grafica...")

    while True:
        key = cv2.waitKey(100) & 0xFF

        # VERIFICAR SI LA VENTANA FUE CERRADA CON LA X
        try:
            if cv2.getWindowProperty("OCR - Reconocimiento Inteligente", cv2.WND_PROP_VISIBLE) < 1:
                safe_print("\nMenu principal cerrado con X - Finalizando programa...")
                cv2.destroyAllWindows()  # Cerrar todas las ventanas
                return "0"  # Retornar "0" para salir del programa
        except:
            # Si hay error al verificar la ventana, asumir que fue cerrada
            safe_print("\nMenu principal cerrado - Finalizando programa...")
            cv2.destroyAllWindows()  # Cerrar todas las ventanas
            return "0"  # Retornar "0" para salir del programa

        if 49 <= key <= 52:  # Teclas 1-4 (ahora solo 4 opciones)
            opcion = chr(key)
            cv2.destroyWindow("OCR - Reconocimiento Inteligente")
            return opcion
        elif key == 27:  # ESC
            cv2.destroyWindow("OCR - Reconocimiento Inteligente")
            return "0"

def crear_ventana_estado(titulo, mensaje, tipo="info"):
    """Crea una ventana de estado con diseño profesional mejorado"""
    # Crear ventana
    cv2.namedWindow(titulo, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(titulo, 600, 250)

    try:
        cv2.setWindowProperty(titulo, cv2.WND_PROP_TOPMOST, 1)
    except:
        pass

    # Crear fondo
    bg = np.zeros((250, 600, 3), dtype=np.uint8)

    # Color según tipo
    if tipo == "info":
        color_borde = (0, 200, 255)  # Naranja
        color_fondo = (35, 35, 55)  # Azul oscuro
        icono = "i"
        color_icono = (0, 200, 255)
    elif tipo == "exito":
        color_borde = (0, 255, 100)  # Verde
        color_fondo = (25, 45, 25)  # Verde oscuro
        icono = "OK"
        color_icono = (0, 255, 100)
    elif tipo == "error":
        color_borde = (0, 0, 255)  # Rojo
        color_fondo = (45, 25, 25)  # Rojo oscuro
        icono = "X"
        color_icono = (0, 0, 255)
    elif tipo == "advertencia":
        color_borde = (0, 255, 255)  # Amarillo
        color_fondo = (45, 45, 25)  # Amarillo oscuro
        icono = "!"
        color_icono = (0, 255, 255)
    else:
        color_borde = (200, 200, 200)
        color_fondo = (35, 35, 35)
        icono = "*"
        color_icono = (200, 200, 200)

    # Fondo principal con efecto de gradiente
    for i in range(250):
        alpha = i / 250
        color_linea = tuple(int(color_fondo[j] * (0.9 + 0.1 * alpha)) for j in range(3))
        cv2.line(bg, (0, i), (600, i), color_linea, 1)

    # Panel central
    cv2.rectangle(bg, (20, 20), (580, 180), color_fondo, -1)
    cv2.rectangle(bg, (20, 20), (580, 180), color_borde, 3)

    # Efecto de bisel
    cv2.line(bg, (20, 20), (580, 20), (80, 80, 120), 2)
    cv2.line(bg, (20, 20), (20, 180), (80, 80, 120), 2)
    cv2.line(bg, (580, 20), (580, 180), (20, 20, 40), 2)
    cv2.line(bg, (20, 180), (580, 180), (20, 20, 40), 2)

    # Icono
    cv2.putText(bg, icono, (40, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color_icono, 2)

    # Título
    cv2.putText(bg, titulo, (80, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

    # Línea separadora
    cv2.line(bg, (80, 55), (550, 55), color_borde, 1)

    # Mensaje (dividido en líneas si es necesario)
    palabras = mensaje.split()
    lineas = []
    linea_actual = ""

    for palabra in palabras:
        if len(linea_actual + " " + palabra) <= 60:
            linea_actual += " " + palabra
        else:
            lineas.append(linea_actual.strip())
            linea_actual = palabra
    if linea_actual:
        lineas.append(linea_actual.strip())

    # Mostrar líneas del mensaje
    for i, linea in enumerate(lineas):
        cv2.putText(bg, linea, (40, 90 + i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)

    # Pie de página
    cv2.rectangle(bg, (0, 190), (600, 250), (25, 25, 40), -1)
    cv2.putText(bg, "Presiona cualquier tecla para continuar...",
                (150, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

    cv2.imshow(titulo, bg)
    cv2.waitKey(0)
    cv2.destroyWindow(titulo)


# ========================================
# FUNCIONES OCR Y CAPTURA
# ========================================

def process_and_ocr_fast(image_input):
    """Versión rápida y eficiente del OCR"""
    if isinstance(image_input, str):
        img = cv2.imread(image_input)
        if img is None:
            return f"Error: No se pudo cargar {image_input}"
    else:
        img = image_input

    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img

    resized = cv2.resize(gray, None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(resized)
    denoised = cv2.GaussianBlur(enhanced, (5, 5), 0)

    _, thresh_otsu = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    thresh_adaptive = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                            cv2.THRESH_BINARY_INV, 15, 2)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    morph_otsu = cv2.morphologyEx(thresh_otsu, cv2.MORPH_CLOSE, kernel)
    morph_adaptive = cv2.morphologyEx(thresh_adaptive, cv2.MORPH_CLOSE, kernel)

    results = []
    configs = [
        r'--psm 7 -c tessedit_char_whitelist=0123456789',
        r'--psm 8 -c tessedit_char_whitelist=0123456789',
    ]

    for morph in [morph_otsu, morph_adaptive]:
        for config in configs:
            text = pytesseract.image_to_string(morph, config=config).strip()
            if text and text.isdigit():
                results.append(text)

    if not results:
        return "FALLO"

    counter = Counter(results)
    two_digit = [r for r in results if len(r) == 2]
    if two_digit:
        return Counter(two_digit).most_common(1)[0][0]

    return counter.most_common(1)[0][0]


def seleccionar_region_manual():
    """Permite seleccionar región con zoom mejorado"""
    screenshot_original = pyautogui.screenshot()
    screenshot_original = np.array(screenshot_original)
    screenshot_original = cv2.cvtColor(screenshot_original, cv2.COLOR_RGB2BGR)

    original_height, original_width = screenshot_original.shape[:2]
    zoom_factor = 1.0
    pan_x, pan_y = 0, 0
    is_panning = False
    pan_start_x, pan_start_y = 0, 0
    roi = []

    max_display_height = 900
    max_display_width = 1600

    display_scale = 1.0
    if original_height > max_display_height or original_width > max_display_width:
        scale_h = max_display_height / original_height
        scale_w = max_display_width / original_width
        display_scale = min(scale_h, scale_w)

    display_image = cv2.resize(screenshot_original,
                               (int(original_width * display_scale),
                                int(original_height * display_scale)))

    working_image = display_image.copy()
    clone = working_image.copy()

    def apply_zoom_and_pan():
        nonlocal working_image
        if zoom_factor == 1.0 and pan_x == 0 and pan_y == 0:
            working_image = display_image.copy()
            return

        h, w = display_image.shape[:2]
        new_w = int(w / zoom_factor)
        new_h = int(h / zoom_factor)

        center_x = w // 2 + pan_x
        center_y = h // 2 + pan_y

        x1 = max(0, center_x - new_w // 2)
        y1 = max(0, center_y - new_h // 2)
        x2 = min(w, center_x + new_w // 2)
        y2 = min(h, center_y + new_h // 2)

        if x2 <= x1 or y2 <= y1:
            return

        cropped = display_image[y1:y2, x1:x2]
        if cropped.size > 0:
            working_image = cv2.resize(cropped, (w, h))

    def click_and_crop(event, x, y, flags, param):
        nonlocal roi, clone, is_panning, pan_start_x, pan_start_y, pan_x, pan_y

        if event == cv2.EVENT_LBUTTONDOWN:
            roi = [(x, y)]
            clone = working_image.copy()

        elif event == cv2.EVENT_MOUSEMOVE:
            if is_panning:
                pan_x += (x - pan_start_x) * 2
                pan_y += (y - pan_start_y) * 2
                pan_start_x, pan_start_y = x, y
                apply_zoom_and_pan()
                clone = working_image.copy()
                if roi:
                    cv2.rectangle(clone, roi[0], (x, y), (0, 255, 0), 2)
                cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", clone)
            elif len(roi) == 1:
                clone = working_image.copy()
                cv2.rectangle(clone, roi[0], (x, y), (0, 255, 0), 2)
                cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", clone)

        elif event == cv2.EVENT_LBUTTONUP:
            roi.append((x, y))
            cv2.rectangle(clone, roi[0], roi[1], (0, 255, 0), 2)
            cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", clone)

        elif event == cv2.EVENT_RBUTTONDOWN:
            is_panning = True
            pan_start_x, pan_start_y = x, y

        elif event == cv2.EVENT_RBUTTONUP:
            is_panning = False

        elif event == cv2.EVENT_MOUSEWHEEL:
            nonlocal zoom_factor
            if flags > 0:
                zoom_factor *= 1.2
            else:
                zoom_factor /= 1.2

            zoom_factor = max(0.1, min(5.0, zoom_factor))
            apply_zoom_and_pan()
            clone = working_image.copy()
            if roi:
                cv2.rectangle(clone, roi[0], roi[1], (0, 255, 0), 2)
            cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", clone)
            safe_print(f"Zoom: {zoom_factor:.1f}x")

    apply_zoom_and_pan()
    clone = working_image.copy()

    cv2.namedWindow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)")
    cv2.setMouseCallback("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", click_and_crop)
    cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", working_image)

    safe_print("Selecciona la region (usa Rueda para ZOOM, Click Derecho para PAN)...")

    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == 13:
            break
        elif key == ord('c'):
            cv2.destroyAllWindows()
            return None
        elif key == ord('r'):
            zoom_factor = 1.0
            pan_x, pan_y = 0, 0
            apply_zoom_and_pan()
            clone = working_image.copy()
            cv2.imshow("Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)", working_image)
            safe_print("Zoom reseteado")

    cv2.destroyAllWindows()

    if len(roi) == 2:
        if zoom_factor != 1.0 or pan_x != 0 or pan_y != 0:
            h, w = display_image.shape[:2]
            new_w = int(w / zoom_factor)
            new_h = int(h / zoom_factor)

            center_x = w // 2 + pan_x
            center_y = h // 2 + pan_y

            orig_x1 = max(0, center_x - new_w // 2)
            orig_y1 = max(0, center_y - new_h // 2)

            scale_x = new_w / w
            scale_y = new_h / h

            roi_display_x1 = orig_x1 + int(roi[0][0] * scale_x)
            roi_display_y1 = orig_y1 + int(roi[0][1] * scale_y)
            roi_display_x2 = orig_x1 + int(roi[1][0] * scale_x)
            roi_display_y2 = orig_x1 + int(roi[1][1] * scale_y)
        else:
            roi_display_x1, roi_display_y1 = roi[0]
            roi_display_x2, roi_display_y2 = roi[1]

        x1 = int(roi_display_x1 / display_scale)
        y1 = int(roi_display_y1 / display_scale)
        x2 = int(roi_display_x2 / display_scale)
        y2 = int(roi_display_y2 / display_scale)

        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)

        x1 = max(0, min(x1, original_width - 1))
        y1 = max(0, min(y1, original_height - 1))
        x2 = max(0, min(x2, original_width))
        y2 = max(0, min(y2, original_height))

        return (x1, y1, x2, y2)

    return None


def capturar_region(region):
    """Captura una región específica de la pantalla"""
    x1, y1, x2, y2 = region
    screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
    img_array = np.array(screenshot)
    img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    return img_array


def captura_con_espacio_rapida():
    """Modo: presiona ESPACIO para capturar región predefinida y procesar"""
    x1, y1, x2, y2 = REGION_CAPTURA

    safe_print("\nModo Captura Rapida con ESPACIO")
    safe_print(f"Region configurada: ({x1}, {y1}) a ({x2}, {y2})")
    safe_print(f"Tamaño: {x2 - x1}x{y2 - y1} pixeles")
    safe_print("\nControles:")
    safe_print("  ESPACIO - Capturar region y procesar con OCR")
    safe_print("  V - Ver region (muestra donde se capturara)")
    safe_print("  ESC - Salir")
    safe_print("\nPresiona ESPACIO cuando quieras capturar...")

    resultados = []

    cv2.namedWindow("Control Rapido", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Control Rapido", 450, 200)

    def actualizar_ventana_control():
        blank = np.zeros((200, 450, 3), dtype=np.uint8)
        # Fondo con gradiente
        for i in range(200):
            color_val = int(30 + (i / 200) * 20)
            blank[i, :] = (color_val, color_val, 50 + color_val)

        cv2.rectangle(blank, (10, 10), (440, 190), (40, 40, 60), -1)
        cv2.rectangle(blank, (10, 10), (440, 190), (0, 200, 255), 2)

        cv2.putText(blank, "CONTROL RAPIDO - CAPTURA CON ESPACIO", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(blank, "ESPACIO = Capturar", (50, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(blank, "V = Ver region", (50, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        cv2.putText(blank, "ESC = Salir", (50, 140),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.putText(blank, f"Region: ({x1},{y1})-({x2},{y2})", (50, 175),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        cv2.imshow("Control Rapido", blank)

    actualizar_ventana_control()

    while True:
        key = cv2.waitKey(100) & 0xFF

        if key == 32:
            safe_print("\nCapturando region predefinida...")
            img_array = capturar_region(REGION_CAPTURA)
            resultado = process_and_ocr_fast(img_array)
            timestamp = time.strftime("%H:%M:%S")
            safe_print(f"[OK] [{timestamp}] Detectado: {resultado}\n")
            resultados.append((timestamp, resultado))
            cv2.imshow("Captura procesada", img_array)
            cv2.waitKey(1500)
            cv2.destroyWindow("Captura procesada")
            actualizar_ventana_control()
            safe_print("Presiona ESPACIO para otra captura...")

        elif key == ord('v') or key == ord('V'):
            safe_print("\nMostrando region de captura...")
            screenshot = pyautogui.screenshot()
            screenshot = np.array(screenshot)
            screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
            cv2.rectangle(screenshot, (x1, y1), (x2, y2), (0, 255, 0), 3)
            cv2.putText(screenshot, f"Region: ({x1},{y1}) a ({x2},{y2})",
                        (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            height, width = screenshot.shape[:2]
            max_height = 900
            if height > max_height:
                scale = max_height / height
                width = int(width * scale)
                screenshot = cv2.resize(screenshot, (width, max_height))
            cv2.imshow("Vista previa - Presiona cualquier tecla", screenshot)
            cv2.waitKey(0)
            cv2.destroyWindow("Vista previa - Presiona cualquier tecla")
            actualizar_ventana_control()

        elif key == 27:
            break

    cv2.destroyAllWindows()

    if resultados:
        safe_print(f"\nTotal de capturas: {len(resultados)}")
        guardar = input("[GUARDAR] ¿Deseas guardar los resultados? (s/n): ")
        if guardar.lower() == 's':
            import csv
            nombre_archivo = f"capturas_{int(time.time())}.csv"
            with open(nombre_archivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'Numero Detectado'])
                writer.writerows(resultados)
            safe_print(f"[OK] Resultados guardados en: {nombre_archivo}")


def modo_captura_con_R():
    """Modo principal: Presiona R para capturar y seleccionar región"""
    safe_print("\n" + "=" * 60)
    safe_print("  MODO CAPTURA CON TECLA R")
    safe_print("=" * 60)
    safe_print("\nInstrucciones:")
    safe_print("1. Presiona R para realizar la captura")
    safe_print("2. Selecciona la region con el mouse")
    safe_print("3. Presiona ENTER para confirmar")
    safe_print("4. El sistema procesara automaticamente con OCR")
    safe_print("5. Presiona ESC para salir")
    safe_print("\nPresiona R para comenzar!")

    region_actual = None
    resultados = []

    cv2.namedWindow("Control Principal - Presiona R", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Control Principal - Presiona R", 500, 280)

    def actualizar_ventana_principal():
        blank = np.zeros((280, 500, 3), dtype=np.uint8)
        # Fondo con gradiente
        for i in range(280):
            color_val = int(30 + (i / 280) * 20)
            blank[i, :] = (color_val, color_val, 50 + color_val)

        cv2.rectangle(blank, (10, 10), (490, 270), (40, 40, 60), -1)
        cv2.rectangle(blank, (10, 10), (490, 270), (0, 200, 255), 2)

        cv2.putText(blank, "CONTROL PRINCIPAL - MODO R", (30, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(blank, "R = Capturar y seleccionar region", (30, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        cv2.putText(blank, "P = Procesar con region actual", (30, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        cv2.putText(blank, "V = Ver region actual", (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 165, 0), 1)
        cv2.putText(blank, "ESC = Salir", (30, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

        if region_actual:
            x1, y1, x2, y2 = region_actual
            cv2.putText(blank, f"Region actual:", (30, 195),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            cv2.putText(blank, f"({x1},{y1})-({x2},{y2})", (30, 215),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

        cv2.putText(blank, f"Capturas realizadas: {len(resultados)}", (30, 245),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 255), 1)

        cv2.imshow("Control Principal - Presiona R", blank)

    actualizar_ventana_principal()

    while True:
        key = cv2.waitKey(100) & 0xFF

        if key == ord('r') or key == ord('R'):
            safe_print("\nActivando captura...")
            region = seleccionar_region_manual()

            if region:
                region_actual = region
                x1, y1, x2, y2 = region_actual
                safe_print(f"[OK] Region seleccionada: {region_actual}")
                safe_print("Capturando region...")
                img_array = capturar_region(region_actual)
                resultado = process_and_ocr_fast(img_array)
                timestamp = time.strftime("%H:%M:%S")
                safe_print(f"[OK] [{timestamp}] Detectado: {resultado}")
                resultados.append((timestamp, resultado))
                cv2.imshow("Captura - Presiona cualquier tecla", img_array)
                cv2.waitKey(2000)
                cv2.destroyWindow("Captura - Presiona cualquier tecla")
                actualizar_ventana_principal()
                safe_print("\nPresiona R para otra captura o P para procesar con la misma region...")

        elif key == ord('p') or key == ord('P'):
            if region_actual:
                safe_print("\nProcesando con region actual...")
                img_array = capturar_region(region_actual)
                resultado = process_and_ocr_fast(img_array)
                timestamp = time.strftime("%H:%M:%S")
                safe_print(f"[OK] [{timestamp}] Detectado: {resultado}")
                resultados.append((timestamp, resultado))
                cv2.imshow("Captura actual", img_array)
                cv2.waitKey(1500)
                cv2.destroyWindow("Captura actual")
            else:
                safe_print("[ERROR] No hay region configurada. Presiona R primero.")

        elif key == ord('v') or key == ord('V'):
            if region_actual:
                safe_print("\nMostrando region actual...")
                x1, y1, x2, y2 = region_actual
                screenshot = pyautogui.screenshot()
                screenshot = np.array(screenshot)
                screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
                cv2.rectangle(screenshot, (x1, y1), (x2, y2), (0, 255, 0), 3)
                cv2.putText(screenshot, f"Region Actual", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                height, width = screenshot.shape[:2]
                max_height = 900
                if height > max_height:
                    scale = max_height / height
                    width = int(width * scale)
                    screenshot = cv2.resize(screenshot, (width, max_height))
                cv2.imshow("Region Actual - Presiona cualquier tecla", screenshot)
                cv2.waitKey(0)
                cv2.destroyWindow("Region Actual - Presiona cualquier tecla")
            else:
                safe_print("[ERROR] No hay region configurada. Presiona R primero.")

        elif key == 27:
            break

    cv2.destroyAllWindows()

    if resultados:
        safe_print(f"\nTotal de capturas procesadas: {len(resultados)}")
        guardar = input("[GUARDAR] ¿Deseas guardar los resultados? (s/n): ")
        if guardar.lower() == 's':
            import csv
            nombre_archivo = f"capturas_R_{int(time.time())}.csv"
            with open(nombre_archivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'Numero Detectado'])
                writer.writerows(resultados)
            safe_print(f"[OK] Resultados guardados en: {nombre_archivo}")


def monitoreo_continuo_predefinido():
    x1, y1, x2, y2 = REGION_CAPTURA

    safe_print("\n" + "=" * 70)
    safe_print("  MODO MONITOREO CONTINUO PREDEFINIDO")
    safe_print("=" * 70)
    safe_print(f"Region: ({x1}, {y1}) a ({x2}, {y2})")
    safe_print(f"Tamaño: {x2 - x1}x{y2 - y1} pixeles")
    safe_print("Intervalo: 0.5 segundos")
    safe_print("\nControles:")
    safe_print("  ESPACIO - Pausar/Reanudar monitoreo")
    safe_print("  S - Guardar resultados actuales")
    safe_print("  ESC - Salir del monitoreo")
    safe_print("\nIniciando monitoreo...")

    pausado = False
    resultados = []
    contador_capturas = 0

    # CREAR VENTANA CON PROPIEDADES MEJORADAS
    window_name = "Monitoreo Continuo - Region Predefinida"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 650, 450)

    # CONFIGURAR VENTANA SIEMPRE VISIBLE Y EN PRIMER PLANO
    try:
        # Intentar establecer ventana siempre visible (topmost)
        cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
        # Intentar establecer ventana como herramienta (menos interferencia)
        cv2.setWindowProperty(window_name, cv2.WND_PROP_TOOLTIP, 1)
    except:
        safe_print("[INFO] No se pudieron establecer todas las propiedades de ventana")

    # Configurar para mantener el foco
    try:
        # Forzar que la ventana se mantenga activa
        cv2.setWindowProperty(window_name, cv2.WND_PROP_AUTOSIZE, 0)
    except:
        pass

    inicio_monitoreo = time.time()

    try:
        while True:
            # VERIFICAR SI LA VENTANA FUE CERRADA CON LA X (al inicio de cada iteración)
            try:
                if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                    safe_print("\nVentana cerrada con X - Volviendo al menu principal...")
                    return True  # Volver al menú principal
            except:
                # Si hay error al verificar la ventana, asumir que fue cerrada
                safe_print("\nVentana cerrada - Volviendo al menu principal...")
                return True  # Volver al menú principal

            if not pausado:
                img_array = capturar_region(REGION_CAPTURA)
                resultado = process_and_ocr_fast(img_array)
                timestamp = time.strftime("%H:%M:%S")
                tiempo_transcurrido = time.time() - inicio_monitoreo
                resultados.append((timestamp, resultado, tiempo_transcurrido))
                contador_capturas += 1

                display_img = img_array.copy()
                h, w = display_img.shape[:2]

                scale_factor = min(400 / h, 600 / w) * 0.8
                if scale_factor < 1:
                    display_img = cv2.resize(display_img,
                                             (int(w * scale_factor), int(h * scale_factor)))
                    h, w = display_img.shape[:2]

                display_height = 450
                display_width = 650
                final_display = np.ones((display_height, display_width, 3), dtype=np.uint8) * 40

                img_y = (display_height - h) // 2
                img_x = (display_width - w) // 2

                if img_y >= 0 and img_x >= 0:
                    final_display[img_y:img_y + h, img_x:img_x + w] = display_img

                # Interfaz de monitoreo mejorada
                cv2.putText(final_display, f"MONITOREO CONTINUO", (10, 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.putText(final_display, f"Region: ({x1},{y1})-({x2},{y2})", (10, 55),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                cv2.putText(final_display, f"Captura #{contador_capturas}", (10, 75),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

                color_resultado = (0, 255, 0) if resultado != "FALLO" else (0, 0, 255)
                cv2.putText(final_display, f"ULTIMO RESULTADO: {resultado}",
                            (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color_resultado, 2)

                cv2.putText(final_display, f"Hora: {timestamp}", (10, 130),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

                cv2.putText(final_display, "ULTIMOS RESULTADOS:", (10, 155),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)

                ultimos_resultados = resultados[-5:]
                for i, (ts, res, _) in enumerate(ultimos_resultados):
                    color = (0, 255, 0) if res != "FALLO" else (0, 0, 255)
                    cv2.putText(final_display, f"{ts}: {res}", (20, 180 + i * 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

                exitosos = [r for r in resultados if r[1] != "FALLO"]
                tasa_exito = len(exitosos) / len(resultados) * 100 if resultados else 0
                cv2.putText(final_display, f"Tasa exito: {tasa_exito:.1f}%", (10, 305),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

                estado = "PAUSADO" if pausado else "EJECUTANDO"
                color_estado = (0, 0, 255) if pausado else (0, 255, 0)
                cv2.putText(final_display, f"ESTADO: {estado}", (10, 330),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_estado, 2)

                cv2.putText(final_display, "Controles: ESPACIO=Pausa, S=Guardar, ESC=Salir",
                            (10, 360), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)

                # Barra de progreso
                progreso = min(1.0, tiempo_transcurrido / 60.0)  # 1 minuto máximo
                cv2.rectangle(final_display, (10, 375), (640, 385), (50, 50, 50), -1)
                cv2.rectangle(final_display, (10, 375), (10 + int(630 * progreso), 385), (0, 200, 255), -1)
                cv2.putText(final_display, f"Tiempo: {tiempo_transcurrido:.0f}s", (10, 400),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)

                # MOSTRAR SIEMPRE LA VENTANA Y FORZAR ACTUALIZACIÓN
                cv2.imshow(window_name, final_display)

                # FORZAR QUE LA VENTANA SE MANTENGA EN PRIMER PLANO
                try:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
                except:
                    pass

                safe_print(f"[{timestamp}] Captura #{contador_capturas}: {resultado}")

            # PROCESAR TECLAS CON waitKey CORTO PARA MANTENER RESPONSIVIDAD
            key = cv2.waitKey(50) & 0xFF  # Reducido a 50ms para mejor responsividad

            if key == 32:  # ESPACIO
                pausado = not pausado
                estado = "PAUSADO" if pausado else "REANUDADO"
                safe_print(f"\nMonitoreo {estado}")

                # Forzar actualización inmediata del estado
                try:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
                except:
                    pass

            elif key == ord('s') or key == ord('S'):
                if resultados:
                    guardar_resultados_actuales(resultados)
                else:
                    safe_print("[ERROR] No hay resultados para guardar")

            elif key == 27:  # ESC
                safe_print("\nDeteniendo monitoreo... Volviendo al menu principal")
                return True  # Volver al menú principal

            # PEQUEÑA PAUSA SI NO ESTÁ PAUSADO PARA NO SOBRECARGAR CPU
            if not pausado:
                # Calcular tiempo restante para siguiente captura
                time_since_last = time.time() % 2.0
                time_remaining = max(0.05, 2.0 - time_since_last)
                time.sleep(min(0.05, time_remaining))

    except KeyboardInterrupt:
        safe_print("\nMonitoreo interrumpido por el usuario - Volviendo al menu principal")
        return True  # Volver al menú principal

    finally:
        # SOLO CERRAR ESTA VENTANA AL FINALIZAR
        try:
            cv2.destroyWindow(window_name)
        except:
            pass

        if resultados:
            safe_print(f"\nRESUMEN FINAL DEL MONITOREO:")
            safe_print(f"   Total de capturas: {contador_capturas}")
            safe_print(f"   Tiempo total: {time.time() - inicio_monitoreo:.1f} segundos")
            exitosos = [r for r in resultados if r[1] != "FALLO"]
            safe_print(f"   Lecturas exitosas: {len(exitosos)}")
            safe_print(f"   Tasa de exito: {len(exitosos) / len(resultados) * 100:.1f}%")
            safe_print(f"\n   Ultimos 10 resultados:")
            for ts, res, _ in resultados[-10:]:
                safe_print(f"     {ts}: {res}")
    return True  # Por defecto, volver al menú principal


def guardar_resultados_actuales(resultados):
    """Guarda los resultados actuales en un archivo CSV"""
    import csv
    timestamp_archivo = time.strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"monitoreo_continuo_{timestamp_archivo}.csv"

    with open(nombre_archivo, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'Numero_Detectado', 'Tiempo_Transcurrido_Segundos'])
        for timestamp, resultado, tiempo in resultados:
            writer.writerow([timestamp, resultado, f"{tiempo:.1f}"])

    safe_print(f"[OK] Resultados guardados en: {nombre_archivo}")
    safe_print(f"Total de registros: {len(resultados)}")
    return nombre_archivo


def main():
    """Función principal con interfaz gráfica mejorada"""
    safe_print("Iniciando OCR - Reconocimiento Inteligente")
    safe_print("Interfaz profesional mejorada cargada correctamente")

    while True:
        opcion = mostrar_menu_principal()

        if opcion == "0":
            safe_print("\nHasta pronto! Gracias por usar OCR Professional!")
            cv2.destroyAllWindows()  # Asegurar que todas las ventanas se cierren
            break  # Salir del bucle y finalizar el programa

        elif opcion == "1":
            crear_ventana_estado("Modo 1 Seleccionado",
                                 "Captura de region de pantalla\nSeleccion manual inicial con herramientas avanzadas",
                                 "info")
            region = seleccionar_region_manual()
            if region:
                safe_print(f"\n[OK] Region seleccionada: {region}")
                img = capturar_region(region)
                resultado = process_and_ocr_fast(img)
                safe_print(f"\nResultado: {resultado}")
                crear_ventana_estado("Prueba Completada",
                                     f"Region: {region}\nResultado OCR: {resultado}", "exito")

        elif opcion == "2":
            if USAR_REGION_PREDEFINIDA:
                crear_ventana_estado("Modo 2 Seleccionado",
                                     "Captura RAPIDA con ESPACIO\nUsando region predefinida para maxima velocidad",
                                     "info")
                captura_con_espacio_rapida()
            else:
                crear_ventana_estado("Configuracion Requerida",
                                     "[ERROR] USAR_REGION_PREDEFINIDA esta en False\nUsa Modo 5 para configurar una region",
                                     "error")

        elif opcion == "3":
            modo_captura_con_R()

        elif opcion == "4":
            if USAR_REGION_PREDEFINIDA:
                # La función ahora retorna True si debe volver al menú
                volver_al_menu = monitoreo_continuo_predefinido()
                if volver_al_menu:
                    continue  # Volver al menú principal
            else:
                crear_ventana_estado("Configuracion Requerida",
                                     "[ERROR] USAR_REGION_PREDEFINIDA esta en False\nUsa Modo 5 para configurar una region",
                                     "error")

        # Preguntar si volver al menú (solo si no se cerró con la X)
        if opcion != "0":
            try:
                continuar = input("\nVolver al menu principal? (s/n): ")
            except UnicodeEncodeError:
                continuar = input("\nVolver al menu principal? (s/n): ")

            if continuar.lower() != 's':
                safe_print("\nHasta pronto! Gracias por usar OCR Professional!")
                cv2.destroyAllWindows()  # Cerrar todas las ventanas
                break

if __name__ == "__main__":
    try:
        version = pytesseract.get_tesseract_version()
        safe_print(f"[OK] Tesseract OCR detectado: v{version}\n")
    except Exception as e:
        safe_print("[ERROR] Tesseract OCR no esta instalado o no se encuentra en el PATH")
        safe_print("\nInstrucciones de instalacion:")
        safe_print("  Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        safe_print("  macOS: brew install tesseract")
        safe_print("  Linux: sudo apt install tesseract-ocr")
        exit(1)

    try:
        import pyautogui
        from PIL import ImageGrab
    except ImportError:
        safe_print("[ERROR] Faltan dependencias para captura de pantalla")
        safe_print("\nEjecuta: pip install pyautogui pillow")
        exit(1)

    # Verificar encoding al inicio
    safe_print("Verificando compatibilidad de caracteres especiales...")
    if EMOJI_SUPPORT:
        safe_print("Modo emojis: ACTIVADO")
    else:
        safe_print("Modo compatible: Usando texto descriptivo")
        safe_print("La funcionalidad principal no se ve afectada")

    main()