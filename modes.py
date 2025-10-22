"""
Módulo de Modos de Operación
Contiene todos los modos de funcionamiento del OCR
"""

import cv2
import numpy as np
import time
import csv
from collections import Counter

# Importar módulos
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from main import safe_print, REGION_CAPTURA, USAR_REGION_PREDEFINIDA
from ocr import OCREngine


class MenuManager:
    """Gestiona el menú principal y la navegación"""

    def __init__(self):
        self.ocr = OCREngine()

    def configurar_ventana_fija(self, nombre_ventana, tamaño=None):
        """Configurar ventana para que se mantenga siempre fija y visible"""
        try:
            # Hacer ventana siempre visible (topmost)
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_TOPMOST, 1)

            # Evitar que se minimice
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_AUTOSIZE, 0)

            # Forzar que se mantenga en primer plano
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_VISIBLE, 1)

            # Configurar tamaño si se especifica
            if tamaño:
                cv2.resizeWindow(nombre_ventana, tamaño[0], tamaño[1])

        except Exception as e:
            safe_print(f"[INFO] No se pudieron establecer todas las propiedades para {nombre_ventana}")

    def run(self):
        """Ejecutar el bucle principal del menú"""
        while True:
            opcion = self.mostrar_menu_principal()

            if opcion == "0":
                self.salir_programa()
                break

            elif opcion == "1":
                self.ejecutar_modo_manual()

            elif opcion == "2":
                self.ejecutar_modo_rapido()

            elif opcion == "3":
                self.ejecutar_modo_r()

            elif opcion == "4":
                self.ejecutar_modo_monitoreo()

    def mostrar_menu_principal(self):
        """Mostrar menú principal y obtener selección"""
        nombre_ventana = "OCR - Reconocimiento Inteligente"

        # Crear y configurar ventana como fija
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana, (900, 700))

        menu_bg = self.crear_ventana_menu_principal()
        cv2.imshow(nombre_ventana, menu_bg)

        safe_print("OCR - RECONOCIMIENTO INTELIGENTE")
        safe_print("VENTANAS SIEMPRE VISIBLES - Modo fijado")
        self.imprimir_opciones_menu()

        return self.esperar_seleccion_menu(nombre_ventana)

    def crear_ventana_menu_principal(self):
        """Crear ventana de menú principal"""
        # Crear imagen de fondo
        menu_bg = np.zeros((700, 900, 3), dtype=np.uint8)

        # Fondo degradado
        for i in range(700):
            color_val = int(15 + (i / 700) * 25)
            menu_bg[i, :] = (color_val, color_val, 45 + color_val)

        # Encabezado
        cv2.rectangle(menu_bg, (0, 0), (900, 100), (25, 25, 55), -1)
        cv2.rectangle(menu_bg, (0, 0), (900, 100), (0, 180, 255), 3)

        # Título
        texto_titulo = "OCR - RECONOCIMIENTO INTELIGENTE"
        cv2.putText(menu_bg, texto_titulo, (152, 52),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 3)
        cv2.putText(menu_bg, texto_titulo, (150, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 220, 255), 3)

        # Panel de opciones
        cv2.rectangle(menu_bg, (40, 120), (860, 620), (35, 35, 55), -1)
        cv2.rectangle(menu_bg, (40, 120), (860, 620), (0, 180, 255), 2)

        # Título del panel
        titulo_panel = "SELECCIONA UN MODO DE OPERACION"
        cv2.putText(menu_bg, titulo_panel, (80, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Opciones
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

        y_positions = [200, 280, 360, 440]
        colors = [(0, 255, 200), (0, 255, 100), (255, 255, 0), (255, 200, 0)]

        for i, (opcion, desc, y_pos, color) in enumerate(zip(opciones, descripciones, y_positions, colors)):
            cv2.rectangle(menu_bg, (60, y_pos - 35), (840, y_pos + 50), (45, 45, 65), -1)
            cv2.rectangle(menu_bg, (60, y_pos - 35), (840, y_pos + 50), color, 2)

            cv2.circle(menu_bg, (80, y_pos), 15, color, -1)
            cv2.putText(menu_bg, str(i + 1), (75, y_pos + 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            cv2.putText(menu_bg, opcion, (110, y_pos),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.putText(menu_bg, desc, (110, y_pos + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 200), 1)

        # Pie de página
        cv2.rectangle(menu_bg, (0, 630), (900, 700), (25, 25, 45), -1)
        instruccion = "Presiona un numero (1-4) para seleccionar opcion | ESC para salir"
        cv2.putText(menu_bg, instruccion, (100, 660),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

        return menu_bg

    def imprimir_opciones_menu(self):
        """Imprimir opciones del menú en consola"""
        safe_print("\nOpciones disponibles:")
        safe_print("1. Capturar region de pantalla (seleccion manual)")
        safe_print("2. Captura RAPIDA con ESPACIO (region predefinida)")
        safe_print("3. MODO R - Presiona R para capturar region")
        safe_print("4. MONITOREO CONTINUO (2 segundos)")
        safe_print("\nSelecciona una opcion en la ventana grafica...")

    def esperar_seleccion_menu(self, nombre_ventana):
        """Esperar selección del usuario en el menú"""
        while True:
            key = cv2.waitKey(100) & 0xFF

            # Verificar si la ventana fue cerrada
            try:
                if cv2.getWindowProperty(nombre_ventana, cv2.WND_PROP_VISIBLE) < 1:
                    safe_print("\nMenu principal cerrado - Finalizando programa...")
                    cv2.destroyAllWindows()
                    return "0"
            except:
                safe_print("\nMenu principal cerrado - Finalizando programa...")
                cv2.destroyAllWindows()
                return "0"

            if 49 <= key <= 52:  # Teclas 1-4
                opcion = chr(key)
                cv2.destroyWindow(nombre_ventana)
                return opcion
            elif key == 27:  # ESC
                cv2.destroyWindow(nombre_ventana)
                return "0"

    def ejecutar_modo_manual(self):
        """Modo 1: Captura manual de región"""
        safe_print("\n=== MODO CAPTURA MANUAL ===")
        region = self.ocr.seleccionar_region_manual()
        if region:
            safe_print(f"[OK] Region seleccionada: {region}")
            img = self.ocr.capturar_region(region)
            resultado = self.ocr.process_and_ocr_fast(img)
            safe_print(f"\nResultado OCR: {resultado}")
            self.mostrar_ventana_estado("Prueba Completada",
                                      f"Region: {region}\nResultado: {resultado}", "exito")

    def ejecutar_modo_rapido(self):
        """Modo 2: Captura rápida con ESPACIO - VENTANA FIJA"""
        if not USAR_REGION_PREDEFINIDA:
            safe_print("[ERROR] USAR_REGION_PREDEFINIDA está en False")
            return

        safe_print("\n=== MODO CAPTURA RAPIDA ===")
        safe_print(f"Region predefinida: {REGION_CAPTURA}")
        safe_print("Controles: ESPACIO=Capturar, V=Ver region, ESC=Salir")

        resultados = []
        nombre_ventana = "Control Rapido"

        # Crear y configurar ventana como fija
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana, (450, 200))

        while True:
            # Actualizar ventana de control
            self.crear_ventana_control_rapido()

            key = cv2.waitKey(100) & 0xFF

            if key == 32:  # ESPACIO
                img_array = self.ocr.capturar_region(REGION_CAPTURA)
                resultado = self.ocr.process_and_ocr_fast(img_array)
                timestamp = time.strftime("%H:%M:%S")
                safe_print(f"[OK] [{timestamp}] Detectado: {resultado}")
                resultados.append((timestamp, resultado))

                # Mostrar captura en ventana temporal también fija
                ventana_captura = "Captura procesada"
                cv2.namedWindow(ventana_captura, cv2.WINDOW_NORMAL)
                self.configurar_ventana_fija(ventana_captura, (400, 300))
                cv2.imshow(ventana_captura, img_array)
                cv2.waitKey(1500)
                cv2.destroyWindow(ventana_captura)

            elif key == ord('v') or key == ord('V'):
                self.mostrar_region_actual()

            elif key == 27:  # ESC
                break

        cv2.destroyWindow(nombre_ventana)
        self.guardar_resultados_si_necesario(resultados, "rapida")

    def ejecutar_modo_r(self):
        """Modo 3: Captura con tecla R - VENTANA FIJA"""
        safe_print("\n=== MODO CAPTURA CON R ===")
        safe_print("Controles: R=Capturar, P=Procesar, V=Ver region, ESC=Salir")

        region_actual = None
        resultados = []
        nombre_ventana = "Control Principal - Presiona R"

        # Crear y configurar ventana como fija
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana, (500, 280))

        while True:
            # Actualizar ventana de control
            self.crear_ventana_control_principal(region_actual, len(resultados))

            key = cv2.waitKey(100) & 0xFF

            if key == ord('r') or key == ord('R'):
                region = self.ocr.seleccionar_region_manual()
                if region:
                    region_actual = region
                    img_array = self.ocr.capturar_region(region_actual)
                    resultado = self.ocr.process_and_ocr_fast(img_array)
                    timestamp = time.strftime("%H:%M:%S")
                    safe_print(f"[OK] [{timestamp}] Detectado: {resultado}")
                    resultados.append((timestamp, resultado))

                    # Mostrar captura en ventana temporal fija
                    ventana_captura = "Captura"
                    cv2.namedWindow(ventana_captura, cv2.WINDOW_NORMAL)
                    self.configurar_ventana_fija(ventana_captura, (400, 300))
                    cv2.imshow(ventana_captura, img_array)
                    cv2.waitKey(2000)
                    cv2.destroyWindow(ventana_captura)

            elif key == ord('p') or key == ord('P'):
                if region_actual:
                    img_array = self.ocr.capturar_region(region_actual)
                    resultado = self.ocr.process_and_ocr_fast(img_array)
                    timestamp = time.strftime("%H:%M:%S")
                    safe_print(f"[OK] [{timestamp}] Detectado: {resultado}")
                    resultados.append((timestamp, resultado))
                else:
                    safe_print("[ERROR] No hay region configurada")

            elif key == ord('v') or key == ord('V'):
                if region_actual:
                    self.mostrar_region_actual(region_actual)
                else:
                    safe_print("[ERROR] No hay region configurada")

            elif key == 27:
                break

        cv2.destroyWindow(nombre_ventana)
        self.guardar_resultados_si_necesario(resultados, "modo_r")

    def ejecutar_modo_monitoreo(self):
        """Modo 4: Monitoreo continuo - VENTANA SIEMPRE FIJA"""
        if not USAR_REGION_PREDEFINIDA:
            safe_print("[ERROR] USAR_REGION_PREDEFINIDA está en False")
            return

        safe_print("\n=== MODO MONITOREO CONTINUO ===")
        safe_print("Controles: ESPACIO=Pausar, S=Guardar, ESC=Salir")

        pausado = False
        resultados = []
        contador = 0
        inicio = time.time()
        nombre_ventana = "Monitoreo Continuo"

        # Crear y configurar ventana como SIEMPRE FIJA
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana, (650, 450))

        try:
            while True:
                # VERIFICAR SI LA VENTANA SIGUE ABIERTA
                try:
                    if cv2.getWindowProperty(nombre_ventana, cv2.WND_PROP_VISIBLE) < 1:
                        safe_print("\nVentana de monitoreo cerrada")
                        break
                except:
                    break

                if not pausado:
                    img_array = self.ocr.capturar_region(REGION_CAPTURA)
                    resultado = self.ocr.process_and_ocr_fast(img_array)
                    timestamp = time.strftime("%H:%M:%S")
                    tiempo_transcurrido = time.time() - inicio
                    resultados.append((timestamp, resultado, tiempo_transcurrido))
                    contador += 1

                    # Mostrar en ventana (siempre visible)
                    self.actualizar_ventana_monitoreo(img_array, resultado, timestamp,
                                                     contador, len(resultados), pausado,
                                                     tiempo_transcurrido, resultados, nombre_ventana)

                    safe_print(f"[{timestamp}] Captura #{contador}: {resultado}")

                # Procesar teclas con ventana siempre activa
                key = cv2.waitKey(50) & 0xFF

                if key == 32:  # ESPACIO
                    pausado = not pausado
                    safe_print(f"\nMonitoreo {'PAUSADO' if pausado else 'REANUDADO'}")

                elif key == ord('s') or key == ord('S'):
                    if resultados:
                        self.guardar_resultados_monitoreo(resultados)

                elif key == 27:  # ESC
                    break

                # FORZAR QUE LA VENTANA SE MANTENGA SIEMPRE VISIBLE
                try:
                    cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_TOPMOST, 1)
                except:
                    pass

        except KeyboardInterrupt:
            safe_print("\nMonitoreo interrumpido")

        finally:
            try:
                cv2.destroyWindow(nombre_ventana)
            except:
                pass
            if resultados:
                self.mostrar_resumen_monitoreo(resultados, contador, inicio)

    def actualizar_ventana_monitoreo(self, img_array, resultado, timestamp,
                                   contador, total_resultados, pausado,
                                   tiempo_transcurrido, resultados, nombre_ventana):
        """Actualizar ventana de monitoreo manteniéndola siempre visible"""
        display_img = img_array.copy()
        h, w = display_img.shape[:2]

        scale_factor = min(400 / h, 600 / w) * 0.8
        if scale_factor < 1:
            display_img = cv2.resize(display_img,
                                   (int(w * scale_factor), int(h * scale_factor)))
            h, w = display_img.shape[:2]

        display_height, display_width = 450, 650
        final_display = np.ones((display_height, display_width, 3), dtype=np.uint8) * 40

        img_y = (display_height - h) // 2
        img_x = (display_width - w) // 2

        if img_y >= 0 and img_x >= 0:
            final_display[img_y:img_y + h, img_x:img_x + w] = display_img

        # Información en pantalla
        cv2.putText(final_display, f"MONITOREO CONTINUO", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(final_display, f"Captura #{contador}", (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        color_resultado = (0, 255, 0) if resultado != "FALLO" else (0, 0, 255)
        cv2.putText(final_display, f"RESULTADO: {resultado}", (10, 85),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color_resultado, 2)

        estado = "PAUSADO" if pausado else "EJECUTANDO"
        color_estado = (0, 0, 255) if pausado else (0, 255, 0)
        cv2.putText(final_display, f"ESTADO: {estado}", (10, 115),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_estado, 2)

        # FORZAR ACTUALIZACIÓN Y VISIBILIDAD
        cv2.imshow(nombre_ventana, final_display)
        try:
            cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_TOPMOST, 1)
        except:
            pass

    def crear_ventana_control_rapido(self):
        """Crear ventana de control rápido"""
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

        x1, y1, x2, y2 = REGION_CAPTURA
        cv2.putText(blank, f"Region: ({x1},{y1})-({x2},{y2})", (50, 175),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

        cv2.imshow("Control Rapido", blank)

    def crear_ventana_control_principal(self, region_actual=None, num_capturas=0):
        """Crear ventana de control principal"""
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

        cv2.putText(blank, f"Capturas realizadas: {num_capturas}", (30, 245),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 255), 1)

        cv2.imshow("Control Principal - Presiona R", blank)

    def mostrar_region_actual(self, region=None):
        """Mostrar región actual en pantalla completa con ventana fija"""
        region = region or REGION_CAPTURA
        x1, y1, x2, y2 = region

        safe_print("\nMostrando region de captura...")
        import pyautogui
        screenshot = pyautogui.screenshot()
        screenshot = np.array(screenshot)
        screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
        cv2.rectangle(screenshot, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(screenshot, f"Region: ({x1},{y1}) a ({x2},{y2})",
                    (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Configurar ventana como fija
        nombre_ventana = "Vista previa - Presiona cualquier tecla"
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana)

        height, width = screenshot.shape[:2]
        max_height = 900
        if height > max_height:
            scale = max_height / height
            width = int(width * scale)
            screenshot = cv2.resize(screenshot, (width, max_height))

        cv2.imshow(nombre_ventana, screenshot)
        cv2.waitKey(0)
        cv2.destroyWindow(nombre_ventana)

    def mostrar_ventana_estado(self, titulo, mensaje, tipo="info"):
        """Mostrar ventana de estado como fija"""
        nombre_ventana = titulo

        # Crear ventana y configurar como fija
        cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
        self.configurar_ventana_fija(nombre_ventana, (600, 250))

        # Crear contenido de la ventana (simplificado)
        bg = np.zeros((250, 600, 3), dtype=np.uint8)
        bg.fill(40)  # Fondo gris oscuro

        cv2.putText(bg, titulo, (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # Dividir mensaje en líneas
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

        # Mostrar líneas
        for i, linea in enumerate(lineas):
            cv2.putText(bg, linea, (50, 120 + i * 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)

        cv2.putText(bg, "Presiona cualquier tecla para continuar...", (150, 220),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

        cv2.imshow(nombre_ventana, bg)
        cv2.waitKey(0)
        cv2.destroyWindow(nombre_ventana)

    def guardar_resultados_si_necesario(self, resultados, tipo):
        """Guardar resultados si el usuario lo solicita"""
        if resultados:
            safe_print(f"\nTotal de capturas: {len(resultados)}")
            guardar = input("¿Deseas guardar los resultados? (s/n): ")
            if guardar.lower() == 's':
                nombre = f"capturas_{tipo}_{int(time.time())}.csv"
                with open(nombre, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Timestamp', 'Numero Detectado'])
                    writer.writerows(resultados)
                safe_print(f"[OK] Resultados guardados en: {nombre}")

    def guardar_resultados_monitoreo(self, resultados):
        """Guardar resultados de monitoreo"""
        timestamp_archivo = time.strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"monitoreo_{timestamp_archivo}.csv"

        with open(nombre_archivo, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Numero_Detectado', 'Tiempo_Transcurrido_Segundos'])
            for timestamp, resultado, tiempo in resultados:
                writer.writerow([timestamp, resultado, f"{tiempo:.1f}"])

        safe_print(f"[OK] Resultados guardados en: {nombre_archivo}")

    def mostrar_resumen_monitoreo(self, resultados, contador, inicio):
        """Mostrar resumen del monitoreo"""
        safe_print(f"\nRESUMEN FINAL:")
        safe_print(f"   Total de capturas: {contador}")
        safe_print(f"   Tiempo total: {time.time() - inicio:.1f} segundos")
        exitosos = [r for r in resultados if r[1] != "FALLO"]
        safe_print(f"   Lecturas exitosas: {len(exitosos)}")
        safe_print(f"   Tasa de exito: {len(exitosos) / len(resultados) * 100:.1f}%")

    def salir_programa(self):
        """Salir del programa"""
        safe_print("\nHasta pronto! Gracias por usar OCR Professional!")
        cv2.destroyAllWindows()