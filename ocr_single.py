#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR Script Independiente - Procesamiento de imágenes de carpeta
Ejecutar directamente: python ocr.py
"""

import cv2
import pytesseract
import numpy as np
from collections import Counter
import os
import glob
import re

# Configurar Tesseract (ajusta la ruta según tu sistema)
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

# CONFIGURACIÓN - Ruta de la carpeta con imágenes
RUTA_CARPETA = "templates_pair/angle_pair"  # Cambia esta ruta según necesites


def process_and_ocr_fast(image_input):
    """Versión rápida y eficiente del OCR - Ahora con soporte para números negativos"""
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

    # Preprocesamiento
    resized = cv2.resize(gray, None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(resized)
    denoised = cv2.GaussianBlur(enhanced, (5, 5), 0)

    # Múltiples métodos de thresholding
    _, thresh_otsu = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    thresh_adaptive = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                            cv2.THRESH_BINARY_INV, 15, 2)

    # Mejora morfológica
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    morph_otsu = cv2.morphologyEx(thresh_otsu, cv2.MORPH_CLOSE, kernel)
    morph_adaptive = cv2.morphologyEx(thresh_adaptive, cv2.MORPH_CLOSE, kernel)

    # Múltiples configuraciones OCR - AHORA INCLUYE SIGNOS NEGATIVOS
    results = []
    configs = [
        r'--psm 7 -c tessedit_char_whitelist=-0123456789',  # Incluye el signo negativo
        r'--psm 8 -c tessedit_char_whitelist=-0123456789',
        r'--psm 7',  # Sin whitelist para casos difíciles
        r'--psm 8',
    ]

    for morph in [morph_otsu, morph_adaptive]:
        for config in configs:
            text = pytesseract.image_to_string(morph, config=config).strip()

            # Limpiar y validar el texto
            cleaned_text = clean_and_validate_number(text)
            if cleaned_text:
                results.append(cleaned_text)

    if not results:
        return "FALLO"

    # Análisis de resultados
    counter = Counter(results)

    # Priorizar números de 2-3 dígitos (incluyendo el signo negativo)
    valid_numbers = [r for r in results if is_valid_number(r)]
    if valid_numbers:
        return Counter(valid_numbers).most_common(1)[0][0]

    return counter.most_common(1)[0][0]


def clean_and_validate_number(text):
    """
    Limpia y valida el texto para extraer números (positivos y negativos)
    """
    if not text:
        return None

    # Patrón para números enteros positivos y negativos
    # Coincide con: -123, 123, -45, 67, etc.
    pattern = r'^-?\d+$'

    # Primero verificar si el texto ya es un número válido
    if re.match(pattern, text):
        return text

    # Si no, intentar extraer números del texto
    numbers = re.findall(r'-?\d+', text)
    if numbers:
        # Devolver el primer número encontrado
        return numbers[0]

    return None


def is_valid_number(text):
    """
    Verifica si el texto es un número válido (positivo o negativo)
    """
    if not text:
        return False

    # Verificar formato de número entero
    pattern = r'^-?\d+$'
    if re.match(pattern, text):
        # Verificar que no sea solo un signo negativo
        if text == "-":
            return False
        # Verificar que tenga al menos un dígito
        if len(text.replace('-', '')) == 0:
            return False
        return True

    return False


def procesar_carpeta_imagenes(ruta_carpeta):
    """
    Procesa todas las imágenes en una carpeta usando OCR
    y devuelve los resultados
    """
    resultados = []

    # Verificar si la carpeta existe
    if not os.path.exists(ruta_carpeta):
        print(f"[ERROR] La carpeta '{ruta_carpeta}' no existe")
        return resultados

    # Buscar archivos de imagen comunes (SOLO UNA VEZ)
    extensiones = ['*.png', '*.jpg', '*.jpeg', '*.bmp', '*.tiff', '*.tif']
    archivos_imagen = []

    for extension in extensiones:
        patron = os.path.join(ruta_carpeta, extension)
        archivos_encontrados = glob.glob(patron)
        archivos_imagen.extend(archivos_encontrados)

    # Eliminar duplicados (por si acaso)
    archivos_imagen = list(set(archivos_imagen))

    # Ordenar archivos alfabéticamente
    archivos_imagen.sort()

    if not archivos_imagen:
        print(f"[ERROR] No se encontraron imágenes en la carpeta '{ruta_carpeta}'")
        return resultados

    print(f"\n[INFO] Encontradas {len(archivos_imagen)} imágenes en '{ruta_carpeta}'")
    print("Procesando imágenes...\n")

    for archivo in archivos_imagen:
        nombre_archivo = os.path.basename(archivo)

        try:
            # Procesar imagen con OCR
            resultado = process_and_ocr_fast(archivo)
            resultados.append((nombre_archivo, resultado))

            # Mostrar con indicador especial si es negativo
            if resultado.startswith('-'):
                print(f"{nombre_archivo} -> {resultado} [NEGATIVO]")
            else:
                print(f"{nombre_archivo} -> {resultado}")

        except Exception as e:
            error_msg = f"Error procesando {nombre_archivo}: {str(e)}"
            print(f"[ERROR] {error_msg}")
            resultados.append((nombre_archivo, f"ERROR: {str(e)}"))

    return resultados


def mostrar_resultados_consola(resultados):
    """Muestra los resultados formateados en consola"""
    if not resultados:
        print("No hay resultados para mostrar")
        return

    print("\n" + "=" * 60)
    print("RESULTADOS DEL PROCESAMIENTO OCR")
    print("=" * 60)

    # Mostrar lista de resultados
    for archivo, resultado in resultados:
        if resultado.startswith('-'):
            print(f"{archivo:30} → {resultado} [NEGATIVO]")
        else:
            print(f"{archivo:30} → {resultado}")

    print("=" * 60)

    # Estadísticas
    exitosos_positivos = [r for r in resultados if r[1].isdigit()]
    exitosos_negativos = [r for r in resultados if r[1].startswith('-') and r[1][1:].isdigit()]
    exitosos = exitosos_positivos + exitosos_negativos
    fallos = [r for r in resultados if r[1] == "FALLO"]
    errores = [r for r in resultados if r[1].startswith("ERROR")]

    print(f"\nESTADÍSTICAS:")
    print(f"  Total de imágenes: {len(resultados)}")
    print(f"  Reconocimientos exitosos: {len(exitosos)}")
    print(f"    - Positivos: {len(exitosos_positivos)}")
    print(f"    - Negativos: {len(exitosos_negativos)}")
    print(f"  Fallos de reconocimiento: {len(fallos)}")
    print(f"  Errores de procesamiento: {len(errores)}")

    if exitosos:
        # Convertir a números enteros
        numeros = []
        for _, resultado in exitosos:
            if resultado.startswith('-'):
                numeros.append(int(resultado))
            else:
                numeros.append(int(resultado))

        print(f"  Rango numérico: {min(numeros)} - {max(numeros)}")
        print(f"  Promedio: {sum(numeros) / len(numeros):.2f}")

        # Mostrar números detectados
        print(f"\nNÚMEROS DETECTADOS: {sorted(numeros)}")

        # Mostrar estadísticas separadas para positivos y negativos
        positivos = [n for n in numeros if n >= 0]
        negativos = [n for n in numeros if n < 0]

        if positivos:
            print(f"\nNÚMEROS POSITIVOS: {sorted(positivos)}")
            print(f"  Cantidad: {len(positivos)}")
            print(f"  Rango: {min(positivos)} - {max(positivos)}")

        if negativos:
            print(f"\nNÚMEROS NEGATIVOS: {sorted(negativos)}")
            print(f"  Cantidad: {len(negativos)}")
            print(f"  Rango: {min(negativos)} - {max(negativos)}")


def main():
    """Función principal cuando se ejecuta el script directamente"""
    print("OCR Script - Procesamiento de carpeta de imágenes")
    print(f"Procesando carpeta: {RUTA_CARPETA}")
    print("-" * 50)
    print("AHORA CON SOPORTE PARA NÚMEROS NEGATIVOS")
    print("-" * 50)

    # Procesar la carpeta
    resultados = procesar_carpeta_imagenes(RUTA_CARPETA)

    # Mostrar resultados
    mostrar_resultados_consola(resultados)


if __name__ == "__main__":
    # Verificar dependencias
    try:
        version = pytesseract.get_tesseract_version()
        print(f"[OK] Tesseract OCR detectado: v{version}")
    except Exception as e:
        print("[ERROR] Tesseract OCR no está instalado o no se encuentra en el PATH")
        print("Instala Tesseract OCR y ajusta la ruta en TESSERACT_PATH")
        exit(1)

    try:
        import cv2

        print("[OK] OpenCV detectado")
    except ImportError:
        print("[ERROR] OpenCV no está instalado")
        print("Ejecuta: pip install opencv-python")
        exit(1)

    # Ejecutar el procesamiento
    main()