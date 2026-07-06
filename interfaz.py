import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sys
import io

# Importamos la función de simulación desde nuestro archivo principal
try:
    from main import ejecutar_simulador
except ImportError:
    raise ImportError("Asegúrate de que el archivo 'main.py' esté en la misma carpeta que este script.")

class AplicacionSoftwareFJ:
    def __init__(self, root):
        self.root = root
        self.root.title("Software FJ - Sistema Integral de Gestión")
        self.root.geometry("750x550")
        self.root.configure(padx=20, pady=20)

        # Configuración de estilos
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=("Helvetica", 10, "bold"), padding=6)
        style.configure("TLabel", font=("Helvetica", 11))

        # Título Principal
        lbl_titulo = ttk.Label(self.root, text="Panel de Control - Software FJ", font=("Helvetica", 16, "bold"))
        lbl_titulo.pack(pady=(0, 15))

        # Marco de Botones
        frame_botones = ttk.Frame(self.root)
        frame_botones.pack(fill=tk.X, pady=10)

        btn_simular = ttk.Button(frame_botones, text="▶ Ejecutar Simulación", command=self.correr_simulacion)
        btn_simular.pack(side=tk.LEFT, padx=10, expand=True)

        btn_logs = ttk.Button(frame_botones, text="📄 Cargar Logs (app.log)", command=self.cargar_logs)
        btn_logs.pack(side=tk.RIGHT, padx=10, expand=True)

        # Etiqueta de la consola
        lbl_consola = ttk.Label(self.root, text="Salida de Consola / Visor de Logs:")
        lbl_consola.pack(anchor=tk.W, pady=(10, 5))

        # Área de Texto con Scroll para mostrar resultados
        self.txt_pantalla = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            width=80, 
            height=20, 
            font=("Consolas", 9), 
            state=tk.DISABLED,
            bg="#1e1e1e",
            fg="#00ff00"
        )
        self.txt_pantalla.pack(fill=tk.BOTH, expand=True)

    def escribir_pantalla(self, texto, limpiar=False):
        """Escribe texto en el área de la consola de la interfaz."""
        self.txt_pantalla.config(state=tk.NORMAL)
        if limpiar:
            self.txt_pantalla.delete('1.0', tk.END)
        self.txt_pantalla.insert(tk.END, texto + "\n")
        self.txt_pantalla.see(tk.END)
        self.txt_pantalla.config(state=tk.DISABLED)

    def correr_simulacion(self):
        """Captura la salida de la consola de main.py y la muestra en Tkinter."""
        self.escribir_pantalla("Iniciando simulación de 10 operaciones...", limpiar=True)
        
        # Redirigimos el print estándar a una variable de texto en memoria
        salida_capturada = io.StringIO()
        sys.stdout = salida_capturada
        
        try:
            # Ejecutamos la lógica importada de main.py
            ejecutar_simulador()
            resultado = salida_capturada.getvalue()
            
            # Mostramos el resultado en la interfaz
            self.escribir_pantalla(resultado)
            messagebox.showinfo("Éxito", "La simulación de 10 escenarios finalizó correctamente sin interrumpir el sistema.\n\nRevise el archivo de logs.")
        except Exception as e:
            messagebox.showerror("Error Crítico", f"El sistema falló de manera no controlada:\n{e}")
        finally:
            # Restauramos la salida estándar de Python
            sys.stdout = sys.__stdout__

    def cargar_logs(self):
        """Lee el archivo app.log y lo muestra en la interfaz."""
        try:
            with open('app.log', 'r') as file:
                logs = file.read()
            self.escribir_pantalla("--- CARGANDO HISTORIAL DE AUDITORÍA (app.log) ---\n", limpiar=True)
            self.escribir_pantalla(logs)
        except FileNotFoundError:
            messagebox.showwarning("Archivo no encontrado", "Aún no existe el archivo 'app.log'. Ejecuta la simulación primero para generarlo.")
            self.escribir_pantalla("Error: Archivo app.log no encontrado.", limpiar=True)


if __name__ == "__main__":
    # Inicialización de la ventana de Tkinter
    ventana_principal = tk.Tk()
    app = AplicacionSoftwareFJ(ventana_principal)
    ventana_principal.mainloop()