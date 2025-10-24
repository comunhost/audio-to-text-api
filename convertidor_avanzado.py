#!/usr/bin/env python3
"""
Convertidor Avanzado de Audio a Texto con Detección de Hablantes
================================================================

Funciones avanzadas:
- Detección básica de múltiples hablantes
- Análisis de pausas y segmentación
- Exportación detallada a Excel
- Análisis de conversaciones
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
from openpyxl.utils.dataframe import dataframe_to_rows
import datetime
import json
import re

def get_resource_path(relative_path):
    """Obtiene la ruta correcta de recursos."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class AudioAnalyzer:
    """Analizador de audio para detección básica de hablantes."""
    
    def __init__(self):
        self.segments = []
    
    def analyze_audio_segments(self, texto_completo):
        """Analiza el texto para detectar posibles cambios de hablante."""
        if not texto_completo:
            return []
        
        # Dividir por patrones que sugieren cambios de hablante
        patrones_cambio = [
            r'\.\s+',  # Punto seguido de espacio
            r'\?\s+',  # Pregunta seguida de espacio
            r'!\s+',   # Exclamación seguida de espacio
            r',\s+',   # Coma con pausa larga
        ]
        
        # Dividir el texto en segmentos
        segmentos = [texto_completo]
        for patron in patrones_cambio:
            nuevos_segmentos = []
            for segmento in segmentos:
                nuevos_segmentos.extend(re.split(patron, segmento))
            segmentos = [s.strip() for s in nuevos_segmentos if s.strip()]
        
        # Analizar cada segmento
        resultados = []
        tiempo_acumulado = 0
        
        for i, segmento in enumerate(segmentos):
            if not segmento:
                continue
                
            # Estimar duración basada en longitud del texto
            duracion_estimada = max(2, len(segmento) * 0.1)  # ~0.1 seg por carácter
            
            # Simular detección de hablante basada en patrones
            hablante = self._detectar_hablante(segmento, i)
            
            # Analizar el tono/tipo de mensaje
            tipo_mensaje = self._analizar_tipo_mensaje(segmento)
            
            resultado = {
                'segmento': i + 1,
                'hablante': hablante,
                'tiempo_inicio': tiempo_acumulado,
                'tiempo_fin': tiempo_acumulado + duracion_estimada,
                'duracion': duracion_estimada,
                'texto': segmento,
                'palabras': len(segmento.split()),
                'caracteres': len(segmento),
                'tipo_mensaje': tipo_mensaje,
                'confianza': self._calcular_confianza(segmento)
            }
            
            resultados.append(resultado)
            tiempo_acumulado += duracion_estimada + 0.5  # Pausa entre segmentos
        
        return resultados
    
    def _detectar_hablante(self, texto, indice):
        """Detecta el hablante basado en patrones del texto."""
        # Patrones que sugieren diferentes hablantes
        patrones_hablante_a = [
            r'^(hola|bueno|ok|si|claro|perfecto)',
            r'(pregunta|duda|consulta)',
            r'\?$'  # Termina en pregunta
        ]
        
        patrones_hablante_b = [
            r'^(no|bueno|entonces|por favor)',
            r'(respuesta|explicación|información)',
            r'\.$'  # Termina en afirmación
        ]
        
        texto_lower = texto.lower()
        
        # Buscar patrones
        for patron in patrones_hablante_a:
            if re.search(patron, texto_lower):
                return "Hablante A"
        
        for patron in patrones_hablante_b:
            if re.search(patron, texto_lower):
                return "Hablante B"
        
        # Si no encuentra patrones, alternar basado en posición
        return "Hablante A" if indice % 2 == 0 else "Hablante B"
    
    def _analizar_tipo_mensaje(self, texto):
        """Analiza el tipo de mensaje."""
        texto_lower = texto.lower()
        
        if '?' in texto:
            return "Pregunta"
        elif any(word in texto_lower for word in ['gracias', 'perfecto', 'excelente', 'bueno']):
            return "Confirmación"
        elif any(word in texto_lower for word in ['no', 'pero', 'sin embargo']):
            return "Objeción"
        elif any(word in texto_lower for word in ['hola', 'buenos', 'saludos']):
            return "Saludo"
        else:
            return "Información"
    
    def _calcular_confianza(self, texto):
        """Calcula un nivel de confianza basado en la claridad del texto."""
        factores = []
        
        # Longitud del texto
        if len(texto) > 20:
            factores.append(0.8)
        elif len(texto) > 10:
            factores.append(0.6)
        else:
            factores.append(0.4)
        
        # Presencia de puntuación
        if any(p in texto for p in '.!?'):
            factores.append(0.9)
        else:
            factores.append(0.7)
        
        # Palabras comunes bien formadas
        palabras_claras = len([p for p in texto.split() if len(p) > 3])
        if palabras_claras > 3:
            factores.append(0.8)
        else:
            factores.append(0.6)
        
        return round(sum(factores) / len(factores), 2)

class ExcelExporter:
    """Exportador de datos a Excel con formato profesional."""
    
    def __init__(self):
        self.workbook = None
        self.worksheet = None
    
    def export_conversation(self, segments_data, audio_file, output_path):
        """Exporta la conversación analizada a Excel."""
        try:
            # Crear workbook
            self.workbook = openpyxl.Workbook()
            
            # Crear hojas
            self._create_summary_sheet(audio_file, segments_data)
            self._create_detailed_sheet(segments_data)
            self._create_speakers_sheet(segments_data)
            self._create_timeline_sheet(segments_data)
            
            # Guardar archivo
            self.workbook.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error al exportar a Excel: {e}")
            return False
    
    def _create_summary_sheet(self, audio_file, segments_data):
        """Crea la hoja de resumen."""
        ws = self.workbook.active
        ws.title = "Resumen"
        
        # Título
        ws['A1'] = "ANÁLISIS DE CONVERSACIÓN"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws['A1'].font = Font(color="FFFFFF", size=16, bold=True)
        
        # Información del archivo
        ws['A3'] = "Archivo de audio:"
        ws['B3'] = os.path.basename(audio_file)
        ws['A4'] = "Fecha de análisis:"
        ws['B4'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws['A5'] = "Total de segmentos:"
        ws['B5'] = len(segments_data)
        
        # Estadísticas
        total_duracion = sum(s['duracion'] for s in segments_data)
        total_palabras = sum(s['palabras'] for s in segments_data)
        total_caracteres = sum(s['caracteres'] for s in segments_data)
        
        ws['A7'] = "ESTADÍSTICAS"
        ws['A7'].font = Font(bold=True)
        ws['A8'] = "Duración total estimada:"
        ws['B8'] = f"{total_duracion:.1f} segundos"
        ws['A9'] = "Total de palabras:"
        ws['B9'] = total_palabras
        ws['A10'] = "Total de caracteres:"
        ws['B10'] = total_caracteres
        
        # Análisis por hablante
        hablantes = {}
        for segment in segments_data:
            hablante = segment['hablante']
            if hablante not in hablantes:
                hablantes[hablante] = {'segmentos': 0, 'palabras': 0, 'tiempo': 0}
            hablantes[hablante]['segmentos'] += 1
            hablantes[hablante]['palabras'] += segment['palabras']
            hablantes[hablante]['tiempo'] += segment['duracion']
        
        ws['A12'] = "ANÁLISIS POR HABLANTE"
        ws['A12'].font = Font(bold=True)
        
        row = 13
        for hablante, stats in hablantes.items():
            ws[f'A{row}'] = hablante
            ws[f'B{row}'] = f"{stats['segmentos']} segmentos"
            ws[f'C{row}'] = f"{stats['palabras']} palabras"
            ws[f'D{row}'] = f"{stats['tiempo']:.1f}s"
            row += 1
        
        # Ajustar columnas
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
    
    def _create_detailed_sheet(self, segments_data):
        """Crea la hoja detallada."""
        ws = self.workbook.create_sheet("Conversación Detallada")
        
        # Encabezados
        headers = [
            "Segmento", "Hablante", "Tiempo Inicio", "Tiempo Fin", 
            "Duración", "Tipo Mensaje", "Palabras", "Caracteres", 
            "Confianza", "Texto Completo"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
        
        # Datos
        for row, segment in enumerate(segments_data, 2):
            ws.cell(row=row, column=1, value=segment['segmento'])
            ws.cell(row=row, column=2, value=segment['hablante'])
            ws.cell(row=row, column=3, value=f"{segment['tiempo_inicio']:.1f}s")
            ws.cell(row=row, column=4, value=f"{segment['tiempo_fin']:.1f}s")
            ws.cell(row=row, column=5, value=f"{segment['duracion']:.1f}s")
            ws.cell(row=row, column=6, value=segment['tipo_mensaje'])
            ws.cell(row=row, column=7, value=segment['palabras'])
            ws.cell(row=row, column=8, value=segment['caracteres'])
            ws.cell(row=row, column=9, value=f"{segment['confianza']*100:.0f}%")
            ws.cell(row=row, column=10, value=segment['texto'])
            
            # Colorear por hablante
            if segment['hablante'] == "Hablante A":
                fill = PatternFill(start_color="E6F3FF", end_color="E6F3FF", fill_type="solid")
            else:
                fill = PatternFill(start_color="F0FFF0", end_color="F0FFF0", fill_type="solid")
            
            for col in range(1, 11):
                ws.cell(row=row, column=col).fill = fill
        
        # Ajustar columnas
        column_widths = [10, 15, 12, 12, 10, 15, 10, 12, 10, 50]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[chr(64 + col)].width = width
    
    def _create_speakers_sheet(self, segments_data):
        """Crea la hoja de análisis de hablantes."""
        ws = self.workbook.create_sheet("Análisis de Hablantes")
        
        # Análisis por hablante
        hablantes_data = {}
        for segment in segments_data:
            hablante = segment['hablante']
            if hablante not in hablantes_data:
                hablantes_data[hablante] = {
                    'segmentos': [],
                    'total_tiempo': 0,
                    'total_palabras': 0,
                    'tipos_mensaje': {}
                }
            
            hablantes_data[hablante]['segmentos'].append(segment)
            hablantes_data[hablante]['total_tiempo'] += segment['duracion']
            hablantes_data[hablante]['total_palabras'] += segment['palabras']
            
            tipo = segment['tipo_mensaje']
            if tipo not in hablantes_data[hablante]['tipos_mensaje']:
                hablantes_data[hablante]['tipos_mensaje'][tipo] = 0
            hablantes_data[hablante]['tipos_mensaje'][tipo] += 1
        
        # Escribir análisis
        ws['A1'] = "ANÁLISIS DETALLADO POR HABLANTE"
        ws['A1'].font = Font(size=14, bold=True)
        
        row = 3
        for hablante, data in hablantes_data.items():
            ws[f'A{row}'] = hablante
            ws[f'A{row}'].font = Font(bold=True, size=12)
            row += 1
            
            ws[f'A{row}'] = "Estadísticas:"
            ws[f'B{row}'] = f"Segmentos: {len(data['segmentos'])}"
            ws[f'C{row}'] = f"Tiempo: {data['total_tiempo']:.1f}s"
            ws[f'D{row}'] = f"Palabras: {data['total_palabras']}"
            row += 1
            
            ws[f'A{row}'] = "Tipos de mensaje:"
            row += 1
            for tipo, cantidad in data['tipos_mensaje'].items():
                ws[f'B{row}'] = f"{tipo}: {cantidad}"
                row += 1
            
            row += 2
    
    def _create_timeline_sheet(self, segments_data):
        """Crea la hoja de línea de tiempo."""
        ws = self.workbook.create_sheet("Línea de Tiempo")
        
        # Encabezados
        ws['A1'] = "Tiempo"
        ws['B1'] = "Hablante"
        ws['C1'] = "Evento"
        ws['D1'] = "Texto"
        
        for col in range(1, 5):
            cell = ws.cell(row=1, column=col)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.font = Font(color="FFFFFF", bold=True)
        
        # Crear eventos
        eventos = []
        for segment in segments_data:
            eventos.append({
                'tiempo': segment['tiempo_inicio'],
                'hablante': segment['hablante'],
                'evento': f"Inicio segmento {segment['segmento']}",
                'texto': segment['texto'][:50] + "..." if len(segment['texto']) > 50 else segment['texto']
            })
        
        # Ordenar por tiempo
        eventos.sort(key=lambda x: x['tiempo'])
        
        # Escribir eventos
        for row, evento in enumerate(eventos, 2):
            ws[f'A{row}'] = f"{evento['tiempo']:.1f}s"
            ws[f'B{row}'] = evento['hablante']
            ws[f'C{row}'] = evento['evento']
            ws[f'D{row}'] = evento['texto']
            
            # Colorear por hablante
            if evento['hablante'] == "Hablante A":
                fill = PatternFill(start_color="E6F3FF", end_color="E6F3FF", fill_type="solid")
            else:
                fill = PatternFill(start_color="F0FFF0", end_color="F0FFF0", fill_type="solid")
            
            for col in range(1, 5):
                ws.cell(row=row, column=col).fill = fill
        
        # Ajustar columnas
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 60

class ConversationAnalyzerGUI:
    """Interfaz gráfica para el analizador de conversaciones."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎤 Analizador Avanzado de Conversaciones")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.archivo_seleccionado = tk.StringVar()
        self.idioma_seleccionado = tk.StringVar(value="es")
        self.modo_analisis = tk.StringVar(value="basico")
        self.estado_conversion = tk.StringVar(value="Listo para analizar")
        self.ffmpeg_path = None
        self.segments_data = []
        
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
                self.status_bar.config(text=f"✅ FFmpeg disponible")
                return
        
        self.status_bar.config(text="⚠️ FFmpeg no encontrado")
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica."""
        # Título
        titulo = tk.Label(
            self.root,
            text="🎤 Analizador Avanzado de Conversaciones",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        titulo.pack(pady=20)
        
        # Subtítulo
        subtitulo = tk.Label(
            self.root,
            text="Detecta hablantes, analiza conversaciones y exporta a Excel",
            font=("Arial", 11),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitulo.pack(pady=(0, 20))
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both', padx=30, pady=10)
        
        # Crear secciones
        self.crear_seccion_archivo(main_frame)
        self.crear_seccion_opciones(main_frame)
        self.crear_seccion_analisis(main_frame)
        self.crear_seccion_exportacion(main_frame)
        self.crear_seccion_resultado(main_frame)
        self.crear_barra_estado()
    
    def crear_seccion_archivo(self, parent):
        """Crea la sección de selección de archivo."""
        archivo_frame = tk.LabelFrame(
            parent,
            text="📁 Archivo de Audio",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        archivo_frame.pack(fill='x', pady=(0, 15))
        
        # Campo y botón
        archivo_entry = tk.Entry(
            archivo_frame,
            textvariable=self.archivo_seleccionado,
            font=("Arial", 10),
            width=70,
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
    
    def crear_seccion_opciones(self, parent):
        """Crea la sección de opciones."""
        opciones_frame = tk.LabelFrame(
            parent,
            text="⚙️ Opciones de Análisis",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        opciones_frame.pack(fill='x', pady=(0, 15))
        
        # Idioma
        idioma_label = tk.Label(opciones_frame, text="🌐 Idioma:", bg='#f0f0f0', font=("Arial", 10))
        idioma_label.grid(row=0, column=0, sticky='w', padx=(0, 10))
        
        idiomas = [("🇪🇸 Español", "es"), ("🇺🇸 Inglés", "en"), ("🇫🇷 Francés", "fr")]
        for i, (texto, valor) in enumerate(idiomas):
            rb = tk.Radiobutton(
                opciones_frame,
                text=texto,
                variable=self.idioma_seleccionado,
                value=valor,
                bg='#f0f0f0',
                font=("Arial", 9)
            )
            rb.grid(row=0, column=i+1, padx=10)
        
        # Modo de análisis
        modo_label = tk.Label(opciones_frame, text="🔍 Modo:", bg='#f0f0f0', font=("Arial", 10))
        modo_label.grid(row=1, column=0, sticky='w', pady=(10, 0), padx=(0, 10))
        
        modos = [
            ("📝 Básico", "basico"),
            ("👥 Detección de Hablantes", "hablantes"),
            ("📊 Análisis Completo", "completo")
        ]
        for i, (texto, valor) in enumerate(modos):
            rb = tk.Radiobutton(
                opciones_frame,
                text=texto,
                variable=self.modo_analisis,
                value=valor,
                bg='#f0f0f0',
                font=("Arial", 9)
            )
            rb.grid(row=1, column=i+1, padx=10, pady=(10, 0))
    
    def crear_seccion_analisis(self, parent):
        """Crea la sección de análisis."""
        analisis_frame = tk.LabelFrame(
            parent,
            text="🔄 Análisis",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        analisis_frame.pack(fill='x', pady=(0, 15))
        
        # Botón analizar
        self.analizar_btn = tk.Button(
            analisis_frame,
            text="🚀 ANALIZAR CONVERSACIÓN",
            command=self.iniciar_analisis,
            bg='#27ae60',
            fg='white',
            font=("Arial", 14, "bold"),
            padx=30,
            pady=10,
            cursor="hand2",
            state='disabled'
        )
        self.analizar_btn.pack(pady=10)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(analisis_frame, mode='indeterminate', length=500)
        self.progress.pack(pady=(0, 10))
        
        # Estado
        estado_label = tk.Label(
            analisis_frame,
            textvariable=self.estado_conversion,
            font=("Arial", 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        estado_label.pack()
    
    def crear_seccion_exportacion(self, parent):
        """Crea la sección de exportación."""
        export_frame = tk.LabelFrame(
            parent,
            text="📊 Exportación",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        export_frame.pack(fill='x', pady=(0, 15))
        
        # Botones de exportación
        botones_frame = tk.Frame(export_frame, bg='#f0f0f0')
        botones_frame.pack()
        
        self.excel_btn = tk.Button(
            botones_frame,
            text="📈 Exportar a Excel",
            command=self.exportar_excel,
            bg='#e67e22',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=20,
            state='disabled'
        )
        self.excel_btn.pack(side='left', padx=(0, 10))
        
        self.json_btn = tk.Button(
            botones_frame,
            text="📄 Exportar JSON",
            command=self.exportar_json,
            bg='#9b59b6',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=20,
            state='disabled'
        )
        self.json_btn.pack(side='left', padx=(0, 10))
        
        self.txt_btn = tk.Button(
            botones_frame,
            text="📝 Exportar TXT",
            command=self.exportar_txt,
            bg='#34495e',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=20,
            state='disabled'
        )
        self.txt_btn.pack(side='left')
    
    def crear_seccion_resultado(self, parent):
        """Crea la sección de resultado."""
        resultado_frame = tk.LabelFrame(
            parent,
            text="📋 Resultado del Análisis",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        resultado_frame.pack(fill='both', expand=True)
        
        # Área de texto con scroll
        self.texto_resultado = scrolledtext.ScrolledText(
            resultado_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            height=15,
            state='disabled'
        )
        self.texto_resultado.pack(fill='both', expand=True)
    
    def crear_barra_estado(self):
        """Crea la barra de estado."""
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
        """Selecciona archivo de audio."""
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
            self.analizar_btn.config(state='normal')
            self.estado_conversion.set("Archivo seleccionado - Listo para analizar")
    
    def iniciar_analisis(self):
        """Inicia el análisis."""
        if not self.archivo_seleccionado.get():
            messagebox.showerror("Error", "Selecciona un archivo de audio")
            return
        
        self.analizar_btn.config(state='disabled')
        self.progress.start(10)
        self.estado_conversion.set("Iniciando análisis...")
        
        # Ejecutar en hilo separado
        thread = threading.Thread(target=self.procesar_audio, daemon=True)
        thread.start()
    
    def procesar_audio(self):
        """Procesa el audio y realiza el análisis."""
        try:
            archivo = self.archivo_seleccionado.get()
            idioma = self.idioma_seleccionado.get()
            modo = self.modo_analisis.get()
            
            # 1. Convertir audio a texto
            self.root.after(0, lambda: self.estado_conversion.set("Convirtiendo audio a texto..."))
            texto_completo = self._convertir_audio_a_texto(archivo, idioma)
            
            if not texto_completo:
                raise Exception("No se pudo transcribir el audio")
            
            # 2. Analizar según el modo
            self.root.after(0, lambda: self.estado_conversion.set("Analizando conversación..."))
            
            if modo == "basico":
                self.segments_data = [{"texto": texto_completo, "hablante": "Único", "segmento": 1}]
            else:
                analyzer = AudioAnalyzer()
                self.segments_data = analyzer.analyze_audio_segments(texto_completo)
            
            # 3. Mostrar resultados
            self.root.after(0, lambda: self.mostrar_resultados())
            
        except Exception as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error en análisis: {e}"))
        finally:
            self.root.after(0, self.finalizar_analisis)
    
    def _convertir_audio_a_texto(self, archivo, idioma):
        """Convierte audio a texto."""
        # Preparar archivo WAV
        if archivo.lower().endswith('.wav'):
            archivo_wav = archivo
            archivo_temporal = None
        else:
            if not self.ffmpeg_path:
                raise Exception("FFmpeg no disponible para convertir formato")
            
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
        
        # Limpiar archivo temporal
        if archivo_temporal and os.path.exists(archivo_temporal):
            try:
                os.remove(archivo_temporal)
            except:
                pass
        
        return texto
    
    def mostrar_resultados(self):
        """Muestra los resultados del análisis."""
        if not self.segments_data:
            return
        
        # Formatear resultados
        resultado_text = "ANÁLISIS DE CONVERSACIÓN\n"
        resultado_text += "=" * 50 + "\n\n"
        
        if len(self.segments_data) == 1 and 'hablante' in self.segments_data[0] and self.segments_data[0]['hablante'] == "Único":
            # Modo básico
            resultado_text += f"TEXTO COMPLETO:\n{self.segments_data[0]['texto']}\n\n"
        else:
            # Modo avanzado
            for i, segment in enumerate(self.segments_data):
                resultado_text += f"SEGMENTO {segment.get('segmento', i+1)}\n"
                resultado_text += f"Hablante: {segment.get('hablante', 'Desconocido')}\n"
                if 'tiempo_inicio' in segment:
                    resultado_text += f"Tiempo: {segment['tiempo_inicio']:.1f}s - {segment['tiempo_fin']:.1f}s\n"
                if 'tipo_mensaje' in segment:
                    resultado_text += f"Tipo: {segment['tipo_mensaje']}\n"
                if 'confianza' in segment:
                    resultado_text += f"Confianza: {segment['confianza']*100:.0f}%\n"
                resultado_text += f"Texto: {segment['texto']}\n"
                resultado_text += "-" * 30 + "\n\n"
        
        # Mostrar en interfaz
        self.texto_resultado.config(state='normal')
        self.texto_resultado.delete(1.0, tk.END)
        self.texto_resultado.insert(tk.END, resultado_text)
        self.texto_resultado.config(state='disabled')
        
        # Habilitar botones de exportación
        self.excel_btn.config(state='normal')
        self.json_btn.config(state='normal')
        self.txt_btn.config(state='normal')
        
        self.estado_conversion.set(f"✅ Análisis completado - {len(self.segments_data)} segmentos procesados")
    
    def mostrar_error(self, mensaje):
        """Muestra error."""
        messagebox.showerror("Error", mensaje)
        self.estado_conversion.set("❌ Error en análisis")
    
    def finalizar_analisis(self):
        """Finaliza el análisis."""
        self.progress.stop()
        self.analizar_btn.config(state='normal')
    
    def exportar_excel(self):
        """Exporta resultados a Excel."""
        if not self.segments_data:
            messagebox.showwarning("Advertencia", "No hay datos para exportar")
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar análisis en Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if archivo:
            try:
                exporter = ExcelExporter()
                if exporter.export_conversation(self.segments_data, self.archivo_seleccionado.get(), archivo):
                    messagebox.showinfo("Éxito", f"Análisis exportado a:\n{archivo}")
                    self.status_bar.config(text=f"Excel exportado: {os.path.basename(archivo)}")
                else:
                    messagebox.showerror("Error", "No se pudo exportar el archivo Excel")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {e}")
    
    def exportar_json(self):
        """Exporta resultados a JSON."""
        if not self.segments_data:
            messagebox.showwarning("Advertencia", "No hay datos para exportar")
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar análisis en JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if archivo:
            try:
                data = {
                    "archivo_audio": os.path.basename(self.archivo_seleccionado.get()),
                    "fecha_analisis": datetime.datetime.now().isoformat(),
                    "modo_analisis": self.modo_analisis.get(),
                    "idioma": self.idioma_seleccionado.get(),
                    "segmentos": self.segments_data
                }
                
                with open(archivo, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                messagebox.showinfo("Éxito", f"Análisis exportado a:\n{archivo}")
                self.status_bar.config(text=f"JSON exportado: {os.path.basename(archivo)}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {e}")
    
    def exportar_txt(self):
        """Exporta resultados a TXT."""
        if not self.segments_data:
            messagebox.showwarning("Advertencia", "No hay datos para exportar")
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar análisis en TXT",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if archivo:
            try:
                contenido = self.texto_resultado.get(1.0, tk.END)
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(contenido)
                
                messagebox.showinfo("Éxito", f"Análisis exportado a:\n{archivo}")
                self.status_bar.config(text=f"TXT exportado: {os.path.basename(archivo)}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {e}")

def main():
    """Función principal."""
    root = tk.Tk()
    app = ConversationAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()