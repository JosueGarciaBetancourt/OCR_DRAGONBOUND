"""
Módulo OCR - Procesamiento de imágenes y reconocimiento de texto
"""

import cv2
import pytesseract
import numpy as np
from collections import Counter
from PIL import ImageGrab
import pyautogui
import re

# Importar configuración desde main
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from main import TESSERACT_PATH, safe_print, REGION_CAPTURA

# Configurar Tesseract
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


class OCREngine:
    """Motor principal de OCR"""

    @staticmethod
    def configurar_ventana_fija(nombre_ventana):
        """Configurar ventana para que se mantenga fija y visible"""
        try:
            # Hacer ventana siempre visible (topmost)
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_TOPMOST, 1)

            # Evitar que se minimice (propiedades de herramienta)
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_AUTOSIZE, 0)

            # Forzar que se mantenga en primer plano
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_VISIBLE, 1)

        except Exception as e:
            safe_print(f"[INFO] No se pudieron establecer todas las propiedades para {nombre_ventana}")

    @staticmethod
    def _clean_and_validate_number(text):
        """
        Limpia y valida el texto para extraer números (positivos y negativos)
        """
        if not text:
            return None

        # Patrón para números enteros positivos y negativos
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

    @staticmethod
    def _is_valid_number(text):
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

    @staticmethod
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
        denoised = cv2.GaussianBlur(enhanced, (5,5), 0)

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

                # Limpiar y validar el texto (nueva funcionalidad)
                cleaned_text = OCREngine._clean_and_validate_number(text)
                if cleaned_text:
                    results.append(cleaned_text)

        if not results:
            return "FALLO"

        # Análisis de resultados
        counter = Counter(results)

        # Priorizar números válidos (positivos y negativos)
        valid_numbers = [r for r in results if OCREngine._is_valid_number(r)]
        if valid_numbers:
            # Priorizar números de 2-3 dígitos (incluyendo el signo negativo)
            optimal_length = [r for r in valid_numbers if 2 <= len(r) <= 4]  # -99 a 999
            if optimal_length:
                return Counter(optimal_length).most_common(1)[0][0]
            return Counter(valid_numbers).most_common(1)[0][0]

        # Fallback a la lógica original para compatibilidad
        two_digit = [r for r in results if len(r) == 2 and r.isdigit()]
        if two_digit:
            return Counter(two_digit).most_common(1)[0][0]

        return counter.most_common(1)[0][0]

    @staticmethod
    def capturar_region(region):
        """Captura una región específica de la pantalla"""
        x1, y1, x2, y2 = region
        screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
        img_array = np.array(screenshot)
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        return img_array

    @staticmethod
    def seleccionar_region_manual():
        """Permite seleccionar región con zoom mejorado y ventana fija"""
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

        nombre_ventana = "Seleccionar Region (ZOOM: Rueda, PAN: Click Derecho)"
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(nombre_ventana, 800, 600)

        # CONFIGURAR VENTANA FIJA - SIEMPRE VISIBLE
        OCREngine.configurar_ventana_fija(nombre_ventana)

        cv2.setMouseCallback(nombre_ventana, click_and_crop)
        cv2.imshow(nombre_ventana, working_image)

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
                cv2.imshow(nombre_ventana, working_image)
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
                roi_display_y2 = orig_y1 + int(roi[1][1] * scale_y)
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