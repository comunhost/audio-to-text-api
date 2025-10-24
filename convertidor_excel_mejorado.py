#!/usr/bin/env python3
"""
Convertidor Excel con Formateo Inteligente
==========================================

Versión mejorada con formateo natural del texto y puntuación coherente.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
import subprocess
import speech_recognition as sr
from pathlib import Path
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
import datetime
import re

def get_resource_path(relative_path):
    """Obtiene la ruta correcta de recursos."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class TextFormatter:
    """Formateador inteligente de texto con puntuación natural."""
    
    def __init__(self):
        # Palabras que típicamente van antes de comas
        self.palabras_coma = {
            'pero', 'sin embargo', 'aunque', 'además', 'también', 'entonces', 
            'por lo tanto', 'es decir', 'o sea', 'bueno', 'mira', 'oye',
            'claro', 'obvio', 'por favor', 'gracias', 'disculpa', 'perdón'
        }
        
        # Conectores que requieren comas
        self.conectores = {
            'y': ', y', 'o': ', o', 'pero': ', pero', 'aunque': ', aunque',
            'sin embargo': ', sin embargo', 'además': ', además', 
            'también': ', también', 'entonces': ', entonces',
            'por lo tanto': ', por lo tanto', 'es decir': ', es decir'
        }
        
        # Patrones de pausas naturales
        self.patrones_pausa = [
            r'\b(bueno|mira|oye|eh|este|esto|eso)\b',
            r'\b(claro|obvio|perfecto|exacto|correcto)\b',
            r'\b(por favor|gracias|disculpa|perdón)\b'
        ]
    
    def format_text(self, texto_raw):
        """Aplica formateo inteligente al texto."""
        if not texto_raw or not texto_raw.strip():
            return ""
        
        # 1. Limpiar texto básico
        texto = self._limpiar_texto_basico(texto_raw)
        
        # 2. Agregar pausas naturales (comas)
        texto = self._agregar_comas_naturales(texto)
        
        # 3. Formatear oraciones
        texto = self._formatear_oraciones(texto)
        
        # 4. Mejorar puntuación final
        texto = self._mejorar_puntuacion_final(texto)
        
        # 5. Ajustar espaciado
        texto = self._ajustar_espaciado(texto)
        
        return texto.strip()
    
    def _limpiar_texto_basico(self, texto):
        """Limpia el texto básico."""
        # Convertir a minúsculas para procesamiento
        texto = texto.strip()
        
        # Remover espacios múltiples
        texto = re.sub(r'\s+', ' ', texto)
        
        # Remover puntuación incorrecta al inicio
        texto = re.sub(r'^[,.;:!?]+\s*', '', texto)
        
        return texto
    
    def _agregar_comas_naturales(self, texto):
        """Agrega comas en pausas naturales."""
        # Palabras que requieren pausa después
        for patron in self.patrones_pausa:
            texto = re.sub(patron + r'(?!\s*[,.;:!?])', r'\1,', texto, flags=re.IGNORECASE)
        
        # Conectores que requieren coma antes
        for conector_simple, conector_con_coma in self.conectores.items():
            if conector_simple in ['y', 'o']:
                # Solo agregar coma si la frase es larga
                patron = r'\s+' + re.escape(conector_simple) + r'\s+'
                texto = re.sub(patron, conector_con_coma + ' ', texto, flags=re.IGNORECASE)
            else:
                patron = r'\b' + re.escape(conector_simple) + r'\b'
                texto = re.sub(patron, conector_con_coma, texto, flags=re.IGNORECASE)
        
        # Agregar comas antes de preguntas directas
        texto = re.sub(r'\s+(qué|cómo|cuándo|dónde|por qué|quién)', r', \1', texto, flags=re.IGNORECASE)
        
        return texto
    
    def _formatear_oraciones(self, texto):
        """Formatea oraciones individuales."""
        # Dividir en segmentos potenciales
        segmentos = re.split(r'([.!?])\s*', texto)
        
        oraciones_formateadas = []
        
        for i, segmento in enumerate(segmentos):
            if segmento.strip():
                if segmento in '.!?':
                    # Es puntuación, agregarla a la oración anterior
                    if oraciones_formateadas:
                        oraciones_formateadas[-1] += segmento
                else:
                    # Es texto de oración
                    oracion_formateada = self._formatear_oracion_individual(segmento)
                    if oracion_formateada:
                        oraciones_formateadas.append(oracion_formateada)
        
        return ' '.join(oraciones_formateadas)
    
    def _formatear_oracion_individual(self, oracion):
        """Formatea una oración individual."""
        if not oracion.strip():
            return ""
        
        oracion = oracion.strip()
        
        # Capitalizar primera palabra
        oracion = oracion[0].upper() + oracion[1:] if len(oracion) > 1 else oracion.upper()
        
        # Ajustar comas duplicadas
        oracion = re.sub(r',\s*,', ',', oracion)
        
        # Espacio después de comas
        oracion = re.sub(r',(?!\s)', ', ', oracion)
        
        # Agregar punto final si no tiene puntuación
        if not oracion.endswith(('.', '!', '?', ':')):
            # Determinar qué puntuación usar
            if any(palabra in oracion.lower() for palabra in ['qué', 'cómo', 'cuándo', 'dónde', 'por qué', 'quién']):
                oracion += '?'
            elif any(palabra in oracion.lower() for palabra in ['genial', 'excelente', 'perfecto', 'increíble']):
                oracion += '!'
            else:
                oracion += '.'
        
        return oracion
    
    def _mejorar_puntuacion_final(self, texto):
        """Mejora la puntuación final del texto."""
        # Corregir espacios antes de puntuación
        texto = re.sub(r'\s+([,.;:!?])', r'\1', texto)
        
        # Asegurar espacio después de puntuación (excepto al final)
        texto = re.sub(r'([.!?:])([A-Za-záéíóúñÁÉÍÓÚÑ])', r'\1 \2', texto)
        texto = re.sub(r'([,;])([A-Za-záéíóúñÁÉÍÓÚÑ])', r'\1 \2', texto)
        
        # Capitalizar después de punto
        texto = re.sub(r'(\.)(\s+)([a-záéíóúñ])', 
                      lambda m: m.group(1) + m.group(2) + m.group(3).upper(), 
                      texto)
        
        # Corregir puntuación doble
        texto = re.sub(r'[.]{2,}', '.', texto)
        texto = re.sub(r'[!]{2,}', '!', texto)
        texto = re.sub(r'[?]{2,}', '?', texto)
        
        return texto
    
    def _ajustar_espaciado(self, texto):
        """Ajusta el espaciado final."""
        # Limpiar espacios múltiples
        texto = re.sub(r'\s+', ' ', texto)
        
        # Remover espacios al inicio y final
        texto = texto.strip()
        
        return texto
    
    def dividir_en_segmentos_inteligentes(self, texto):
        """Divide el texto en segmentos inteligentes para detectar hablantes."""
        # Puntos donde es probable que cambie el hablante
        puntos_cambio = [
            r'\.\s+',  # Después de punto
            r'\?\s+',  # Después de pregunta
            r'!\s+',   # Después de exclamación
            r',\s+(pero|sin embargo|aunque|entonces|bueno|mira|oye)\s+',  # Conectores importantes
        ]
        
        segmentos = [texto]
        
        for patron in puntos_cambio:
            nuevos_segmentos = []
            for segmento in segmentos:
                partes = re.split(patron, segmento)
                nuevos_segmentos.extend([p.strip() for p in partes if p.strip()])
            segmentos = nuevos_segmentos
        
        # Filtrar segmentos muy cortos (probable que no sean cambio de hablante)
        segmentos_filtrados = []
        for segmento in segmentos:
            if len(segmento.split()) >= 3:  # Al menos 3 palabras
                segmentos_filtrados.append(segmento)
            elif segmentos_filtrados:
                # Unir segmentos muy cortos al anterior
                segmentos_filtrados[-1] += " " + segmento
            else:
                segmentos_filtrados.append(segmento)
        
        return segmentos_filtrados

class ImprovedExcelExporter:
    """Exportador mejorado de Excel con texto formateado."""
    
    def __init__(self):
        self.formatter = TextFormatter()
    
    def export_conversation(self, texto_raw, audio_file, output_path):
        """Exporta conversación con texto mejorado."""
        try:
            # Formatear texto
            texto_formateado = self.formatter.format_text(texto_raw)
            
            # Dividir en segmentos inteligentes
            segmentos = self.formatter.dividir_en_segmentos_inteligentes(texto_formateado)
            
            # Crear workbook
            wb = openpyxl.Workbook()
            
            # Hoja 1: Información General
            self._crear_hoja_informacion(wb, texto_formateado, audio_file)
            
            # Hoja 2: Conversación Segmentada
            self._crear_hoja_conversacion(wb, segmentos, texto_raw, texto_formateado)
            
            # Hoja 3: Análisis por Hablante
            self._crear_hoja_analisis(wb, segmentos)
            
            # Hoja 4: Comparación Antes/Después
            self._crear_hoja_comparacion(wb, texto_raw, texto_formateado)
            
            # Guardar
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error al exportar Excel: {e}")
            return False
    
    def _crear_hoja_informacion(self, wb, texto_formateado, audio_file):
        """Crea hoja de información general."""
        ws = wb.active
        ws.title = "Información General"
        
        # Título
        ws['A1'] = "ANÁLISIS DE CONVERSACIÓN CON FORMATEO INTELIGENTE"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws['A1'].font = Font(color="FFFFFF", size=16, bold=True)
        
        # Información
        ws['A3'] = "Archivo:"
        ws['B3'] = os.path.basename(audio_file)
        ws['A4'] = "Fecha de análisis:"
        ws['B4'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws['A5'] = "Caracteres (formateado):"
        ws['B5'] = len(texto_formateado)
        ws['A6'] = "Palabras:"
        ws['B6'] = len(texto_formateado.split())
        ws['A7'] = "Oraciones:"
        ws['B7'] = len(re.findall(r'[.!?]+', texto_formateado))
        
        # Texto formateado
        ws['A9'] = "TEXTO FORMATEADO CON PUNTUACIÓN NATURAL:"
        ws['A9'].font = Font(bold=True, size=12)
        ws['A10'] = texto_formateado
        ws['A10'].alignment = Alignment(wrap_text=True, vertical='top')
        
        # Ajustar columnas
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 60
        ws.row_dimensions[10].height = 150
    
    def _crear_hoja_conversacion(self, wb, segmentos, texto_raw, texto_formateado):
        """Crea hoja de conversación segmentada."""
        ws = wb.create_sheet("Conversación Detallada")
        
        # Encabezados
        headers = ["#", "Hablante", "Texto Formateado", "Palabras", "Caracteres", "Tipo"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)
        
        # Datos
        for i, segmento in enumerate(segmentos, 1):
            hablante = "Hablante A" if i % 2 == 1 else "Hablante B"
            tipo = self._determinar_tipo_segmento(segmento)
            
            ws.cell(row=i+1, column=1, value=i)
            ws.cell(row=i+1, column=2, value=hablante)
            ws.cell(row=i+1, column=3, value=segmento)
            ws.cell(row=i+1, column=4, value=len(segmento.split()))
            ws.cell(row=i+1, column=5, value=len(segmento))
            ws.cell(row=i+1, column=6, value=tipo)
            
            # Colorear por hablante
            fill = PatternFill(start_color="E6F3FF", end_color="E6F3FF", fill_type="solid") if hablante == "Hablante A" else PatternFill(start_color="F0FFF0", end_color="F0FFF0", fill_type="solid")
            
            for col in range(1, 7):
                ws.cell(row=i+1, column=col).fill = fill
                ws.cell(row=i+1, column=col).alignment = Alignment(wrap_text=True, vertical='top')
        
        # Ajustar columnas
        ws.column_dimensions['A'].width = 5
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 60
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 12
        ws.column_dimensions['F'].width = 15
    
    def _crear_hoja_analisis(self, wb, segmentos):
        """Crea hoja de análisis por hablante."""
        ws = wb.create_sheet("Análisis por Hablante")
        
        # Analizar por hablante
        hablante_a = [seg for i, seg in enumerate(segmentos) if i % 2 == 0]
        hablante_b = [seg for i, seg in enumerate(segmentos) if i % 2 == 1]
        
        ws['A1'] = "ANÁLISIS DETALLADO POR HABLANTE"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Hablante A
        ws['A3'] = "HABLANTE A"
        ws['A3'].font = Font(bold=True, size=12, color="0066CC")
        ws['A4'] = f"Intervenciones: {len(hablante_a)}"
        ws['A5'] = f"Palabras totales: {sum(len(seg.split()) for seg in hablante_a)}"
        ws['A6'] = f"Promedio palabras/intervención: {sum(len(seg.split()) for seg in hablante_a) / len(hablante_a) if hablante_a else 0:.1f}"
        
        # Hablante B
        ws['A8'] = "HABLANTE B"
        ws['A8'].font = Font(bold=True, size=12, color="00AA00")
        ws['A9'] = f"Intervenciones: {len(hablante_b)}"
        ws['A10'] = f"Palabras totales: {sum(len(seg.split()) for seg in hablante_b)}"
        ws['A11'] = f"Promedio palabras/intervención: {sum(len(seg.split()) for seg in hablante_b) / len(hablante_b) if hablante_b else 0:.1f}"
        
        # Comparación
        ws['A13'] = "COMPARACIÓN"
        ws['A13'].font = Font(bold=True, size=12)
        total_a = sum(len(seg.split()) for seg in hablante_a)
        total_b = sum(len(seg.split()) for seg in hablante_b)
        total_general = total_a + total_b
        
        ws['A14'] = f"Participación Hablante A: {(total_a/total_general)*100 if total_general > 0 else 0:.1f}%"
        ws['A15'] = f"Participación Hablante B: {(total_b/total_general)*100 if total_general > 0 else 0:.1f}%"
    
    def _crear_hoja_comparacion(self, wb, texto_raw, texto_formateado):
        """Crea hoja de comparación antes/después."""
        ws = wb.create_sheet("Antes vs Después")
        
        ws['A1'] = "COMPARACIÓN: TEXTO ORIGINAL VS FORMATEADO"
        ws['A1'].font = Font(size=14, bold=True)
        
        # Texto original
        ws['A3'] = "TEXTO ORIGINAL (sin formatear):"
        ws['A3'].font = Font(bold=True, color="AA0000")
        ws['A4'] = texto_raw
        ws['A4'].alignment = Alignment(wrap_text=True, vertical='top')
        ws['A4'].fill = PatternFill(start_color="FFE6E6", end_color="FFE6E6", fill_type="solid")
        
        # Texto formateado
        ws['A6'] = "TEXTO FORMATEADO (con puntuación natural):"
        ws['A6'].font = Font(bold=True, color="00AA00")
        ws['A7'] = texto_formateado
        ws['A7'].alignment = Alignment(wrap_text=True, vertical='top')
        ws['A7'].fill = PatternFill(start_color="E6FFE6", end_color="E6FFE6", fill_type="solid")
        
        # Estadísticas de mejora
        ws['A9'] = "MEJORAS APLICADAS:"
        ws['A9'].font = Font(bold=True)
        
        mejoras = [
            "✓ Puntuación natural agregada (comas, puntos)",
            "✓ Mayúsculas al inicio de oraciones",
            "✓ Espaciado corregido",
            "✓ Conectores con comas apropiadas",
            "✓ Segmentación inteligente para hablantes",
            "✓ Detección de preguntas y exclamaciones"
        ]
        
        for i, mejora in enumerate(mejoras, 10):
            ws[f'A{i}'] = mejora
        
        # Ajustar columnas
        ws.column_dimensions['A'].width = 80
        ws.row_dimensions[4].height = 100
        ws.row_dimensions[7].height = 100
    
    def _determinar_tipo_segmento(self, segmento):
        """Determina el tipo de segmento."""
        if '?' in segmento:
            return "Pregunta"
        elif '!' in segmento:
            return "Exclamación"
        elif any(word in segmento.lower() for word in ['gracias', 'perfecto', 'claro', 'bueno']):
            return "Confirmación"
        elif any(word in segmento.lower() for word in ['pero', 'sin embargo', 'aunque']):
            return "Objeción"
        else:
            return "Afirmación"

# Usar la misma GUI pero con el exportador mejorado
class AudioToExcelGUI:
    """Interfaz gráfica con formateo mejorado."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎤 Convertidor Audio a Excel - Formateo Inteligente")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.archivo_seleccionado = tk.StringVar()
        self.idioma_seleccionado = tk.StringVar(value="es")
        self.estado_conversion = tk.StringVar(value="Listo para convertir")
        self.ffmpeg_path = None
        self.texto_transcrito = ""
        
        self.crear_interfaz()
        self.configurar_ffmpeg()
    
    def configurar_ffmpeg(self):
        """Configura FFmpeg."""
        posibles_rutas = [
            get_resource_path("ffmpeg.exe"),
            "ffmpeg.exe",
            os.path.join(os.getcwd(), "ffmpeg.exe")
        ]
        
        for ruta in posibles_rutas:
            if os.path.exists(ruta):
                self.ffmpeg_path = os.path.abspath(ruta)
                self.status_bar.config(text="✅ FFmpeg disponible")
                return
        
        self.status_bar.config(text="⚠️ FFmpeg no encontrado - Solo WAV")
    
    def crear_interfaz(self):
        """Crea la interfaz."""
        # Título
        titulo = tk.Label(
            self.root,
            text="🎤 Convertidor con Formateo Inteligente",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        titulo.pack(pady=20)
        
        # Subtítulo
        subtitulo = tk.Label(
            self.root,
            text="Transcribe audio con puntuación natural y exporta análisis detallado a Excel",
            font=("Arial", 11),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitulo.pack(pady=(0, 20))
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both', padx=20, pady=10)
        
        # Sección archivo
        archivo_frame = tk.LabelFrame(
            main_frame,
            text="📁 Seleccionar Archivo de Audio",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            padx=15,
            pady=15
        )
        archivo_frame.pack(fill='x', pady=(0, 15))
        
        archivo_entry = tk.Entry(
            archivo_frame,
            textvariable=self.archivo_seleccionado,
            font=("Arial", 10),
            width=60,
            state='readonly'
        )
        archivo_entry.pack(side='left', padx=(0, 10))
        
        examinar_btn = tk.Button(
            archivo_frame,
            text="📂 Examinar",
            command=self.seleccionar_archivo,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=20,
            cursor="hand2"
        )
        examinar_btn.pack(side='right')
        
        # Nota sobre mejoras
        nota_frame = tk.Frame(main_frame, bg='#f0f0f0')
        nota_frame.pack(fill='x', pady=(0, 15))
        
        nota_label = tk.Label(
            nota_frame,
            text="✨ NUEVO: Formateo inteligente con comas, puntos y espaciado natural",
            font=("Arial", 10, "italic"),
            bg='#e8f5e8',
            fg='#2d5a2d',
            padx=10,
            pady=5
        )
        nota_label.pack(fill='x')
        
        # Sección idioma
        idioma_frame = tk.LabelFrame(
            main_frame,
            text="🌐 Idioma del Audio",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            padx=15,
            pady=15
        )
        idioma_frame.pack(fill='x', pady=(0, 15))
        
        idiomas = [("🇪🇸 Español", "es"), ("🇺🇸 Inglés", "en"), ("🇫🇷 Francés", "fr")]
        for texto, valor in idiomas:
            rb = tk.Radiobutton(
                idioma_frame,
                text=texto,
                variable=self.idioma_seleccionado,
                value=valor,
                bg='#f0f0f0',
                font=("Arial", 10)
            )
            rb.pack(side='left', padx=20)
        
        # Sección conversión
        conversion_frame = tk.LabelFrame(
            main_frame,
            text="🚀 Conversión y Análisis",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            padx=15,
            pady=15
        )
        conversion_frame.pack(fill='x', pady=(0, 15))
        
        self.convertir_btn = tk.Button(
            conversion_frame,
            text="🎯 CONVERTIR CON FORMATEO INTELIGENTE",
            command=self.iniciar_conversion,
            bg='#27ae60',
            fg='white',
            font=("Arial", 14, "bold"),
            padx=30,
            pady=10,
            cursor="hand2",
            state='disabled'
        )
        self.convertir_btn.pack(pady=10)
        
        self.progress = ttk.Progressbar(conversion_frame, mode='indeterminate', length=500)
        self.progress.pack(pady=(0, 10))
        
        estado_label = tk.Label(
            conversion_frame,
            textvariable=self.estado_conversion,
            font=("Arial", 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        estado_label.pack()
        
        # Sección resultado
        resultado_frame = tk.LabelFrame(
            main_frame,
            text="📝 Texto Transcrito y Formateado",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            padx=15,
            pady=15
        )
        resultado_frame.pack(fill='both', expand=True)
        
        self.texto_resultado = scrolledtext.ScrolledText(
            resultado_frame,
            wrap=tk.WORD,
            font=("Arial", 11),
            height=10,
            state='disabled'
        )
        self.texto_resultado.pack(fill='both', expand=True)
        
        # Barra de estado
        self.status_bar = tk.Label(
            self.root,
            text="Inicializando...",
            relief=tk.SUNKEN,
            anchor='w',
            bg='#ecf0f1',
            font=("Arial", 9)
        )
        self.status_bar.pack(side='bottom', fill='x')
    
    def seleccionar_archivo(self):
        """Selecciona archivo."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[
                ("Archivos de audio", "*.ogg *.mp3 *.wav *.m4a"),
                ("WhatsApp Audio", "*.ogg"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            self.archivo_seleccionado.set(archivo)
            self.convertir_btn.config(state='normal')
            self.estado_conversion.set("Archivo seleccionado - Listo para convertir")
    
    def iniciar_conversion(self):
        """Inicia conversión."""
        if not self.archivo_seleccionado.get():
            messagebox.showerror("Error", "Selecciona un archivo")
            return
        
        self.convertir_btn.config(state='disabled')
        self.progress.start(10)
        self.estado_conversion.set("Iniciando conversión...")
        
        thread = threading.Thread(target=self.procesar_audio, daemon=True)
        thread.start()
    
    def procesar_audio(self):
        """Procesa el audio."""
        try:
            archivo = self.archivo_seleccionado.get()
            idioma = self.idioma_seleccionado.get()
            
            # 1. Convertir audio
            self.root.after(0, lambda: self.estado_conversion.set("Convirtiendo audio a texto..."))
            texto_raw = self._convertir_audio_a_texto(archivo, idioma)
            
            if not texto_raw:
                raise Exception("No se pudo transcribir")
            
            # 2. Formatear texto
            self.root.after(0, lambda: self.estado_conversion.set("Aplicando formateo inteligente..."))
            formatter = TextFormatter()
            self.texto_transcrito = formatter.format_text(texto_raw)
            
            # 3. Mostrar texto
            self.root.after(0, self.mostrar_texto)
            
            # 4. Exportar a Excel
            self.root.after(0, lambda: self.estado_conversion.set("Creando análisis Excel..."))
            
            # Pedir ubicación de Excel
            excel_path = filedialog.asksaveasfilename(
                title="Guardar análisis Excel con formateo inteligente",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            
            if excel_path:
                exporter = ImprovedExcelExporter()
                if exporter.export_conversation(texto_raw, archivo, excel_path):
                    self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                        f"Excel exportado con formateo inteligente:\n{excel_path}\n\n"
                        "El archivo incluye 4 hojas:\n"
                        "• Información General\n"
                        "• Conversación Detallada\n"
                        "• Análisis por Hablante\n"
                        "• Comparación Antes/Después"))
                    self.root.after(0, lambda: self.estado_conversion.set(f"✅ Excel exportado con formateo inteligente"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Error", "No se pudo exportar Excel"))
            else:
                self.root.after(0, lambda: self.estado_conversion.set("✅ Conversión completada"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Error: {e}"))
            self.root.after(0, lambda: self.estado_conversion.set("❌ Error en conversión"))
        finally:
            self.root.after(0, self.finalizar_conversion)
    
    def _convertir_audio_a_texto(self, archivo, idioma):
        """Convierte audio a texto."""
        # Preparar WAV
        if archivo.lower().endswith('.wav'):
            archivo_wav = archivo
            archivo_temporal = None
        else:
            if not self.ffmpeg_path:
                raise Exception("FFmpeg no disponible")
            
            archivo_temporal = archivo + "_temp.wav"
            cmd = [self.ffmpeg_path, "-i", archivo, "-ar", "16000", "-ac", "1", "-f", "wav", archivo_temporal, "-y"]
            result = subprocess.run(cmd, capture_output=True, timeout=60)
            if result.returncode != 0:
                raise Exception("Error al convertir audio")
            archivo_wav = archivo_temporal
        
        # Transcribir
        recognizer = sr.Recognizer()
        with sr.AudioFile(archivo_wav) as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio_data = recognizer.record(source)
        
        lang_codes = {"es": "es-ES", "en": "en-US", "fr": "fr-FR"}
        lang_code = lang_codes.get(idioma, "es-ES")
        texto = recognizer.recognize_google(audio_data, language=lang_code)
        
        # Limpiar temporal
        if archivo_temporal and os.path.exists(archivo_temporal):
            try:
                os.remove(archivo_temporal)
            except:
                pass
        
        return texto
    
    def mostrar_texto(self):
        """Muestra el texto transcrito."""
        self.texto_resultado.config(state='normal')
        self.texto_resultado.delete(1.0, tk.END)
        self.texto_resultado.insert(tk.END, self.texto_transcrito)
        self.texto_resultado.config(state='disabled')
    
    def finalizar_conversion(self):
        """Finaliza conversión."""
        self.progress.stop()
        self.convertir_btn.config(state='normal')

def main():
    """Función principal."""
    root = tk.Tk()
    app = AudioToExcelGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()