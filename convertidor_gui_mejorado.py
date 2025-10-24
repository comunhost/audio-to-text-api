#!/usr/bin/env python3
"""
Frontend Visual Mejorado para Convertidor de Audio a Texto
=========================================================

Versión mejorada que funciona tanto como script como ejecutable.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
import subprocess
import speech_recognition as sr
from pathlib import Path
import tempfile

def get_resource_path(relative_path):
    """Obtiene la ruta correcta de recursos tanto en script como en ejecutable."""
    try:
        # PyInstaller crea una carpeta temporal y almacena la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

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
        self.ffmpeg_path = None
        
        self.crear_interfaz()
        self.configurar_ffmpeg()
    
    def configurar_ffmpeg(self):
        """Configura la ruta de FFmpeg según el entorno."""
        # Buscar FFmpeg en varias ubicaciones
        posibles_rutas = [
            get_resource_path("ffmpeg.exe"),  # En ejecutable
            "ffmpeg.exe",                     # En directorio actual
            os.path.join(os.getcwd(), "ffmpeg.exe")  # Ruta absoluta
        ]
        
        for ruta in posibles_rutas:
            if os.path.exists(ruta):
                self.ffmpeg_path = os.path.abspath(ruta)
                self.status_bar.config(text=f"FFmpeg encontrado: {os.path.basename(ruta)}")
                return
        
        # Si no se encuentra FFmpeg
        self.ffmpeg_path = None
        self.status_bar.config(text="⚠️ FFmpeg no encontrado - Solo archivos WAV")
    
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
        
        # Secciones
        self.crear_seccion_archivo(main_frame)
        self.crear_seccion_opciones(main_frame)
        self.crear_seccion_conversion(main_frame)
        self.crear_seccion_resultado(main_frame)
        self.crear_barra_estado()
    
    def crear_seccion_archivo(self, parent):
        """Crea la sección de selección de archivo."""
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
            text="Formatos: .ogg, .mp3, .wav, .m4a (FFmpeg requerido para no-WAV)",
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
        
        # Botones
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
        """Inicia la conversión."""
        if not self.archivo_seleccionado.get():
            messagebox.showerror("Error", "Selecciona un archivo de audio")
            return
        
        self.convertir_btn.config(state='disabled')
        self.progress.start(10)
        self.estado_conversion.set("Iniciando conversión...")
        
        thread = threading.Thread(target=self.convertir_audio, daemon=True)
        thread.start()
    
    def convertir_audio(self):
        """Convierte el audio a texto."""
        try:
            archivo = self.archivo_seleccionado.get()
            idioma = self.idioma_seleccionado.get()
            
            self.root.after(0, lambda: self.estado_conversion.set("Preparando audio..."))
            
            # Verificar si necesita conversión
            if archivo.lower().endswith('.wav'):
                # Si es WAV, usar directamente
                archivo_wav = archivo
                archivo_temporal = None
            else:
                # Necesita conversión
                if not self.ffmpeg_path:
                    raise Exception("FFmpeg no disponible. Solo se pueden procesar archivos WAV.")
                
                # Crear archivo temporal
                archivo_temporal = archivo + "_temp.wav"
                
                self.root.after(0, lambda: self.estado_conversion.set("Convirtiendo formato..."))
                
                cmd = [
                    self.ffmpeg_path,
                    "-i", archivo,
                    "-ar", "16000",
                    "-ac", "1",
                    "-f", "wav",
                    archivo_temporal,
                    "-y"
                ]
                
                result = subprocess.run(cmd, capture_output=True, timeout=60)
                if result.returncode != 0:
                    raise Exception(f"Error en conversión: {result.stderr.decode()}")
                
                archivo_wav = archivo_temporal
            
            # Transcribir
            self.root.after(0, lambda: self.estado_conversion.set("Transcribiendo..."))
            
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(archivo_wav) as source:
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
            
            # Formatear
            if texto:
                texto = texto.strip()
                if texto:
                    texto = texto[0].upper() + texto[1:]
                if not texto.endswith(('.', '!', '?')):
                    texto += '.'
            
            self.root.after(0, lambda: self.mostrar_resultado(texto, archivo))
            
        except sr.UnknownValueError:
            self.root.after(0, lambda: self.mostrar_error("No se pudo entender el audio"))
        except sr.RequestError as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error del servicio: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.mostrar_error(f"Error: {e}"))
        finally:
            # Limpiar archivos temporales
            if 'archivo_temporal' in locals() and archivo_temporal and os.path.exists(archivo_temporal):
                try:
                    os.remove(archivo_temporal)
                except:
                    pass
            
            self.root.after(0, self.finalizar_conversion)
    
    def mostrar_resultado(self, texto, archivo):
        """Muestra el resultado."""
        self.texto_resultado.config(state='normal')
        self.texto_resultado.delete(1.0, tk.END)
        self.texto_resultado.insert(tk.END, texto)
        self.texto_resultado.config(state='disabled')
        
        # Habilitar botones
        self.copiar_btn.config(state='normal')
        self.guardar_btn.config(state='normal')
        self.descargar_btn.config(state='normal')
        
        self.estado_conversion.set(f"✅ Conversión completada • {len(texto)} caracteres")
        
        # Guardar automáticamente
        nombre_archivo = Path(archivo).stem + "_transcripcion.txt"
        try:
            with open(nombre_archivo, 'w', encoding='utf-8') as f:
                f.write(texto)
            self.ultimo_archivo_guardado = os.path.abspath(nombre_archivo)
            self.status_bar.config(text=f"Guardado: {nombre_archivo}")
        except Exception as e:
            self.status_bar.config(text=f"Error al guardar: {e}")
    
    def mostrar_error(self, mensaje):
        """Muestra error."""
        messagebox.showerror("Error", mensaje)
        self.estado_conversion.set("❌ Error en conversión")
    
    def finalizar_conversion(self):
        """Finaliza conversión."""
        self.progress.stop()
        self.convertir_btn.config(state='normal')
    
    def copiar_resultado(self):
        """Copia resultado."""
        texto = self.texto_resultado.get(1.0, tk.END).strip()
        if texto:
            self.root.clipboard_clear()
            self.root.clipboard_append(texto)
            self.status_bar.config(text="Texto copiado")
    
    def guardar_resultado(self):
        """Guarda resultado."""
        texto = self.texto_resultado.get(1.0, tk.END).strip()
        if not texto:
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar transcripción",
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos", "*.*")]
        )
        
        if archivo:
            try:
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(texto)
                self.status_bar.config(text=f"Guardado: {archivo}")
                messagebox.showinfo("Éxito", f"Guardado en:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar:\n{e}")
    
    def descargar_archivo(self):
        """Descarga archivo."""
        if not self.ultimo_archivo_guardado or not os.path.exists(self.ultimo_archivo_guardado):
            messagebox.showerror("Error", "No hay archivo disponible")
            return
        
        respuesta = messagebox.askyesnocancel(
            "Descargar Transcripción",
            f"Archivo: {os.path.basename(self.ultimo_archivo_guardado)}\n\n"
            "• SÍ: Abrir archivo\n"
            "• NO: Copiar a otra ubicación\n" 
            "• CANCELAR: Cerrar",
            icon='question'
        )
        
        if respuesta is True:
            try:
                if os.name == 'nt':
                    os.startfile(self.ultimo_archivo_guardado)
                self.status_bar.config(text=f"Archivo abierto")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir:\n{e}")
        elif respuesta is False:
            destino = filedialog.asksaveasfilename(
                title="Guardar copia",
                defaultextension=".txt",
                initialvalue=os.path.basename(self.ultimo_archivo_guardado),
                filetypes=[("Archivos de texto", "*.txt"), ("Todos", "*.*")]
            )
            
            if destino:
                try:
                    import shutil
                    shutil.copy2(self.ultimo_archivo_guardado, destino)
                    self.status_bar.config(text=f"Copiado a: {destino}")
                    messagebox.showinfo("Éxito", f"Copiado a:\n{destino}")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo copiar:\n{e}")

def main():
    """Función principal."""
    root = tk.Tk()
    app = AudioConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()