#!/usr/bin/env python3
"""
Convertidor Simple con Excel - Versión que funciona
==================================================

Exportación robusta a Excel con detección básica de hablantes.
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

class SimpleExcelExporter:
    """Exportador simple y robusto a Excel."""
    
    def export_conversation(self, texto_completo, audio_file, output_path):
        """Exporta conversación a Excel de forma simple."""
        try:
            # Crear workbook
            wb = openpyxl.Workbook()
            
            # Hoja 1: Información General
            ws1 = wb.active
            ws1.title = "Información General"
            
            # Encabezado
            ws1['A1'] = "ANÁLISIS DE AUDIO A TEXTO"
            ws1['A1'].font = Font(size=16, bold=True)
            
            # Información del archivo
            ws1['A3'] = "Archivo:"
            ws1['B3'] = os.path.basename(audio_file)
            ws1['A4'] = "Fecha:"
            ws1['B4'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ws1['A5'] = "Caracteres:"
            ws1['B5'] = len(texto_completo)
            ws1['A6'] = "Palabras:"
            ws1['B6'] = len(texto_completo.split())
            
            # Texto completo
            ws1['A8'] = "TEXTO COMPLETO:"
            ws1['A8'].font = Font(bold=True)
            ws1['A9'] = texto_completo
            ws1['A9'].alignment = Alignment(wrap_text=True, vertical='top')
            
            # Ajustar columnas
            ws1.column_dimensions['A'].width = 20
            ws1.column_dimensions['B'].width = 50
            
            # Hoja 2: Análisis por Oraciones
            ws2 = wb.create_sheet("Análisis por Oraciones")
            
            # Encabezados
            headers = ["#", "Texto", "Palabras", "Caracteres", "Hablante Estimado"]
            for col, header in enumerate(headers, 1):
                cell = ws2.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                cell.font = Font(color="FFFFFF", bold=True)
            
            # Dividir en oraciones
            oraciones = self._dividir_en_oraciones(texto_completo)
            
            for i, oracion in enumerate(oraciones, 1):
                if oracion.strip():
                    hablante = "Hablante A" if i % 2 == 1 else "Hablante B"
                    
                    ws2.cell(row=i+1, column=1, value=i)
                    ws2.cell(row=i+1, column=2, value=oracion.strip())
                    ws2.cell(row=i+1, column=3, value=len(oracion.split()))
                    ws2.cell(row=i+1, column=4, value=len(oracion))
                    ws2.cell(row=i+1, column=5, value=hablante)
                    
                    # Colorear por hablante
                    if hablante == "Hablante A":
                        fill = PatternFill(start_color="E6F3FF", end_color="E6F3FF", fill_type="solid")
                    else:
                        fill = PatternFill(start_color="F0FFF0", end_color="F0FFF0", fill_type="solid")
                    
                    for col in range(1, 6):
                        ws2.cell(row=i+1, column=col).fill = fill
            
            # Ajustar columnas
            ws2.column_dimensions['A'].width = 5
            ws2.column_dimensions['B'].width = 60
            ws2.column_dimensions['C'].width = 10
            ws2.column_dimensions['D'].width = 12
            ws2.column_dimensions['E'].width = 18
            
            # Hoja 3: Resumen por Hablante
            ws3 = wb.create_sheet("Resumen por Hablante")
            
            # Contar por hablante
            hablante_a_count = sum(1 for i in range(len(oraciones)) if i % 2 == 0)
            hablante_b_count = len(oraciones) - hablante_a_count
            
            ws3['A1'] = "RESUMEN POR HABLANTE"
            ws3['A1'].font = Font(size=14, bold=True)
            
            ws3['A3'] = "Hablante A:"
            ws3['B3'] = f"{hablante_a_count} intervenciones"
            ws3['A4'] = "Hablante B:"
            ws3['B4'] = f"{hablante_b_count} intervenciones"
            
            ws3['A6'] = "Total de intervenciones:"
            ws3['B6'] = len(oraciones)
            
            # Guardar archivo
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error al exportar Excel: {e}")
            return False
    
    def _dividir_en_oraciones(self, texto):
        """Divide el texto en oraciones."""
        # Dividir por puntos, signos de exclamación y interrogación
        oraciones = re.split(r'[.!?]+', texto)
        return [o.strip() for o in oraciones if o.strip()]

class AudioToExcelGUI:
    """Interfaz gráfica simplificada."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎤 Convertidor Audio a Excel")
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
            text="🎤 Convertidor de Audio a Excel",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        titulo.pack(pady=20)
        
        # Subtítulo
        subtitulo = tk.Label(
            self.root,
            text="Convierte audio a texto y exporta análisis detallado a Excel",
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
            text="📁 Seleccionar Archivo",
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
        
        # Sección idioma
        idioma_frame = tk.LabelFrame(
            main_frame,
            text="🌐 Idioma",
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
            text="🔄 Conversión",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            padx=15,
            pady=15
        )
        conversion_frame.pack(fill='x', pady=(0, 15))
        
        self.convertir_btn = tk.Button(
            conversion_frame,
            text="🚀 CONVERTIR Y EXPORTAR A EXCEL",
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
            text="📝 Texto Transcrito",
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
            self.root.after(0, lambda: self.estado_conversion.set("Convirtiendo audio..."))
            self.texto_transcrito = self._convertir_audio_a_texto(archivo, idioma)
            
            if not self.texto_transcrito:
                raise Exception("No se pudo transcribir")
            
            # 2. Mostrar texto
            self.root.after(0, self.mostrar_texto)
            
            # 3. Exportar a Excel
            self.root.after(0, lambda: self.estado_conversion.set("Exportando a Excel..."))
            
            # Pedir ubicación de Excel
            excel_path = filedialog.asksaveasfilename(
                title="Guardar análisis Excel",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            
            if excel_path:
                exporter = SimpleExcelExporter()
                if exporter.export_conversation(self.texto_transcrito, archivo, excel_path):
                    self.root.after(0, lambda: messagebox.showinfo("Éxito", f"Excel exportado:\n{excel_path}"))
                    self.root.after(0, lambda: self.estado_conversion.set(f"✅ Excel exportado exitosamente"))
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