#!/usr/bin/env python3
"""
Frontend Visual para Convertidor de Audio a Texto
=================================================

Interfaz gráfica con ventanas para convertir audio a texto de forma visual y fácil.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
import subprocess
import speech_recognition as sr
from pathlib import Path

class AudioConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎤 Convertidor de Audio a Texto")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.archivo_seleccionado = tk.StringVar()
        self.idioma_seleccionado = tk.StringVar(value="es")
        self.estado_conversion = tk.StringVar(value="Listo para convertir")
        self.ultimo_archivo_guardado = None
        
        self.crear_interfaz()
        self.verificar_ffmpeg()
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica."""
        # Título principal
        titulo = tk.Label(
            self.root, 
            text="🎤 Convertidor de Audio a Texto",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        titulo.pack(pady=20)
        
        # Subtítulo
        subtitulo = tk.Label(
            self.root,
            text="Convierte audios de WhatsApp y otros formatos a texto",
            font=("Arial", 11),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitulo.pack(pady=(0, 30))
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both', padx=30, pady=10)
        
        # Sección 1: Selección de archivo
        self.crear_seccion_archivo(main_frame)
        
        # Sección 2: Opciones
        self.crear_seccion_opciones(main_frame)
        
        # Sección 3: Conversión
        self.crear_seccion_conversion(main_frame)
        
        # Sección 4: Resultado
        self.crear_seccion_resultado(main_frame)
        
        # Barra de estado
        self.crear_barra_estado()
    
    def crear_seccion_archivo(self, parent):
        """Crea la sección de selección de archivo."""
        # Frame para archivo
        archivo_frame = tk.LabelFrame(
            parent, 
            text="📁 Seleccionar Archivo de Audio",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        archivo_frame.pack(fill='x', pady=(0, 20))
        
        # Campo de archivo
        archivo_entry = tk.Entry(
            archivo_frame,
            textvariable=self.archivo_seleccionado,
            font=("Arial", 10),
            width=60,
            state='readonly'
        )
        archivo_entry.pack(side='left', padx=(0, 10))
        
        # Botón examinar
        examinar_btn = tk.Button(
            archivo_frame,
            text="📂 Examinar",
            command=self.seleccionar_archivo,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5,
            cursor="hand2"
        )
        examinar_btn.pack(side='right')
        
        # Formatos soportados
        formatos = tk.Label(
            archivo_frame,
            text="Formatos soportados: .ogg, .mp3, .wav, .m4a",
            font=("Arial", 9),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        formatos.pack(anchor='w', pady=(10, 0))
    
    def crear_seccion_opciones(self, parent):
        """Crea la sección de opciones."""
        opciones_frame = tk.LabelFrame(
            parent,
            text="⚙️ Opciones",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        opciones_frame.pack(fill='x', pady=(0, 20))
        
        # Idioma
        tk.Label(
            opciones_frame,
            text="🌐 Idioma del audio:",
            font=("Arial", 10),
            bg='#f0f0f0'
        ).pack(anchor='w')
        
        idioma_frame = tk.Frame(opciones_frame, bg='#f0f0f0')
        idioma_frame.pack(fill='x', pady=(5, 0))
        
        idiomas = [
            ("🇪🇸 Español", "es"),
            ("🇺🇸 Inglés", "en"),
            ("🇫🇷 Francés", "fr"),
            ("🇩🇪 Alemán", "de")
        ]
        
        for texto, valor in idiomas:
            rb = tk.Radiobutton(
                idioma_frame,
                text=texto,
                variable=self.idioma_seleccionado,
                value=valor,
                font=("Arial", 9),
                bg='#f0f0f0'
            )
            rb.pack(side='left', padx=(0, 20))
    
    def crear_seccion_conversion(self, parent):
        """Crea la sección de conversión."""
        conversion_frame = tk.LabelFrame(
            parent,
            text="🔄 Conversión",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        conversion_frame.pack(fill='x', pady=(0, 20))
        
        # Botón convertir
        self.convertir_btn = tk.Button(
            conversion_frame,
            text="🎤 CONVERTIR A TEXTO",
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
        
        # Barra de progreso
        self.progress = ttk.Progressbar(
            conversion_frame,
            mode='indeterminate',
            length=400
        )
        self.progress.pack(pady=(0, 10))
        
        # Estado
        self.estado_label = tk.Label(
            conversion_frame,
            textvariable=self.estado_conversion,
            font=("Arial", 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        self.estado_label.pack()
    
    def crear_seccion_resultado(self, parent):
        """Crea la sección de resultado."""
        resultado_frame = tk.LabelFrame(
            parent,
            text="📝 Resultado",
            font=("Arial", 12, "bold"),
            bg='#f0f0f0',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        resultado_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Área de texto
        self.texto_resultado = scrolledtext.ScrolledText(
            resultado_frame,
            wrap=tk.WORD,
            font=("Arial", 11),
            height=8,
            state='disabled'
        )
        self.texto_resultado.pack(fill='both', expand=True, pady=(0, 10))
        
        # Botones de resultado
        botones_frame = tk.Frame(resultado_frame, bg='#f0f0f0')
        botones_frame.pack(fill='x')
        
        self.copiar_btn = tk.Button(
            botones_frame,
            text="📋 Copiar",
            command=self.copiar_resultado,
            bg='#9b59b6',
            fg='white',
            font=("Arial", 10),
            padx=15,
            state='disabled'
        )
        self.copiar_btn.pack(side='left', padx=(0, 10))
        
        self.guardar_btn = tk.Button(
            botones_frame,
            text="💾 Guardar Como",
            command=self.guardar_resultado,
            bg='#e67e22',
            fg='white',
            font=("Arial", 10),
            padx=15,
            state='disabled'
        )
        self.guardar_btn.pack(side='left', padx=(0, 10))
        
        self.descargar_btn = tk.Button(
            botones_frame,
            text="⬇️ Descargar",
            command=self.descargar_archivo,
            bg='#16a085',
            fg='white',
            font=("Arial", 10),
            padx=15,
            state='disabled'
        )
        self.descargar_btn.pack(side='left')
    
    def crear_barra_estado(self):
        """Crea la barra de estado inferior."""
        self.status_bar = tk.Label(
            self.root,
            text="Listo • FFmpeg: Verificando...",
            relief=tk.SUNKEN,
            anchor='w',
            bg='#ecf0f1',
            font=("Arial", 9)
        )
        self.status_bar.pack(side='bottom', fill='x')
    
    def verificar_ffmpeg(self):
        """Verifica si FFmpeg está disponible."""
        def verificar():
            if os.path.exists("ffmpeg.exe"):
                self.status_bar.config(text="Listo • FFmpeg: ✅ Disponible")
            else:
                self.status_bar.config(text="Listo • FFmpeg: ❌ No encontrado")
        
        # Ejecutar en hilo separado
        threading.Thread(target=verificar, daemon=True).start()
    
    def seleccionar_archivo(self):
        """Abre el diálogo para seleccionar archivo."""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[
                ("Archivos de audio", "*.ogg *.mp3 *.wav *.m4a"),
                ("WhatsApp Audio", "*.ogg"),
                ("MP3", "*.mp3"),
                ("WAV", "*.wav"),
                ("M4A", "*.m4a"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            self.archivo_seleccionado.set(archivo)
            self.convertir_btn.config(state='normal')
            self.estado_conversion.set("Archivo seleccionado - Listo para convertir")
    
    def iniciar_conversion(self):
        """Inicia la conversión en un hilo separado."""
        if not self.archivo_seleccionado.get():
            messagebox.showerror("Error", "Por favor selecciona un archivo de audio")
            return
        
        # Deshabilitar botón y iniciar progreso
        self.convertir_btn.config(state='disabled')
        self.progress.start(10)
        self.estado_conversion.set("Convirtiendo audio...")
        
        # Ejecutar conversión en hilo separado
        thread = threading.Thread(target=self.convertir_audio, daemon=True)
        thread.start()
    
    def convertir_audio(self):
        """Convierte el audio a texto."""
        try:
            archivo = self.archivo_seleccionado.get()
            idioma = self.idioma_seleccionado.get()
            
            # Actualizar estado
            self.root.after(0, lambda: self.estado_conversion.set("Preparando archivo..."))
            
            # Crear archivo WAV temporal
            wav_path = archivo + "_temp.wav"
            
            # Convertir audio
            self.root.after(0, lambda: self.estado_conversion.set("Convirtiendo formato..."))
            
            ffmpeg_cmd = [
                os.path.abspath("ffmpeg.exe"),
                "-i", archivo,
                "-ar", "16000",
                "-ac", "1",
                "-f", "wav",
                wav_path,
                "-y"
            ]
            
            result = subprocess.run(ffmpeg_cmd, capture_output=True, timeout=60)
            
            if result.returncode != 0:
                raise Exception("Error al convertir formato de audio")
            
            # Transcribir
            self.root.after(0, lambda: self.estado_conversion.set("Transcribiendo audio..."))
            
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(wav_path) as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio_data = recognizer.record(source)
            
            # Configurar idioma
            lang_codes = {
                "es": "es-ES",
                "en": "en-US", 
                "fr": "fr-FR",
                "de": "de-DE"
            }
            lang_code = lang_codes.get(idioma, "es-ES")
            
            texto = recognizer.recognize_google(audio_data, language=lang_code)
            
            # Formatear texto
            if texto:
                texto = texto.strip()
                if texto:
                    texto = texto[0].upper() + texto[1:]
                if not texto.endswith(('.', '!', '?')):
                    texto += '.'
            
            # Mostrar resultado
            self.root.after(0, lambda: self.mostrar_resultado(texto, archivo))
            
        except sr.UnknownValueError:
            self.root.after(0, lambda: self.mostrar_error("No se pudo entender el audio"))
        except sr.RequestError as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error del servicio: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error: {e}"))
        finally:
            # Limpiar archivo temporal
            if 'wav_path' in locals() and os.path.exists(wav_path):
                os.remove(wav_path)
            
            # Detener progreso y rehabilitar botón
            self.root.after(0, self.finalizar_conversion)
    
    def mostrar_resultado(self, texto, archivo):
        """Muestra el resultado de la conversión."""
        self.texto_resultado.config(state='normal')
        self.texto_resultado.delete(1.0, tk.END)
        self.texto_resultado.insert(tk.END, texto)
        self.texto_resultado.config(state='disabled')
        
        # Habilitar botones
        self.copiar_btn.config(state='normal')
        self.guardar_btn.config(state='normal')
        self.descargar_btn.config(state='normal')
        
        # Actualizar estado
        self.estado_conversion.set(f"✅ Conversión completada • {len(texto)} caracteres")
        
        # Guardar automáticamente
        nombre_archivo = Path(archivo).stem + "_transcripcion.txt"
        try:
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                f.write(texto)
            self.ultimo_archivo_guardado = os.path.abspath(nombre_archivo)
            self.status_bar.config(text=f"Guardado automáticamente: {nombre_archivo}")
        except Exception as e:
            self.status_bar.config(text=f"Error al guardar: {e}")
    
    def mostrar_error(self, mensaje):
        """Muestra un error."""
        messagebox.showerror("Error de Conversión", mensaje)
        self.estado_conversion.set("❌ Error en la conversión")
    
    def finalizar_conversion(self):
        """Finaliza el proceso de conversión."""
        self.progress.stop()
        self.convertir_btn.config(state='normal')
    
    def copiar_resultado(self):
        """Copia el resultado al portapapeles."""
        texto = self.texto_resultado.get(1.0, tk.END).strip()
        if texto:
            self.root.clipboard_clear()
            self.root.clipboard_append(texto)
            self.status_bar.config(text="Texto copiado al portapapeles")
    
    def guardar_resultado(self):
        """Guarda el resultado en un archivo."""
        texto = self.texto_resultado.get(1.0, tk.END).strip()
        if not texto:
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar transcripción",
            defaultextension=".txt",
            filetypes=[
                ("Archivos de texto", "*.txt"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(texto)
                self.status_bar.config(text=f"Guardado: {archivo}")
                messagebox.showinfo("Éxito", f"Transcripción guardada en:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")
    
    def descargar_archivo(self):
        """Descarga/abre el último archivo de transcripción guardado."""
        if not self.ultimo_archivo_guardado or not os.path.exists(self.ultimo_archivo_guardado):
            messagebox.showerror("Error", "No hay archivo de transcripción disponible para descargar")
            return
        
        # Mostrar opciones de descarga
        respuesta = messagebox.askyesnocancel(
            "Descargar Transcripción",
            f"Archivo: {os.path.basename(self.ultimo_archivo_guardado)}\n\n"
            "¿Qué deseas hacer?\n\n"
            "• SÍ: Abrir archivo en el explorador\n"
            "• NO: Copiar a otra ubicación\n" 
            "• CANCELAR: Cerrar este diálogo",
            icon='question'
        )
        
        if respuesta is True:
            # Abrir en explorador
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(self.ultimo_archivo_guardado)
                elif os.name == 'posix':  # macOS/Linux
                    subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', self.ultimo_archivo_guardado])
                
                self.status_bar.config(text=f"Archivo abierto: {os.path.basename(self.ultimo_archivo_guardado)}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")
        
        elif respuesta is False:
            # Copiar a otra ubicación
            destino = filedialog.asksaveasfilename(
                title="Guardar copia de la transcripción",
                defaultextension=".txt",
                initialvalue=os.path.basename(self.ultimo_archivo_guardado),
                filetypes=[
                    ("Archivos de texto", "*.txt"),
                    ("Todos los archivos", "*.*")
                ]
            )
            
            if destino:
                try:
                    import shutil
                    shutil.copy2(self.ultimo_archivo_guardado, destino)
                    self.status_bar.config(text=f"Copia guardada: {destino}")
                    messagebox.showinfo("Éxito", f"Archivo copiado a:\n{destino}")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo copiar el archivo:\n{e}")

def main():
    """Función principal."""
    root = tk.Tk()
    app = AudioConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()