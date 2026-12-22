import re
import tkinter as tk
from tkinter import simpledialog, ttk

TAREA_LIBRE = "OPERACIÓN: Estudio Libre"
TAREA_NUEVA = "[+] AÑADIR NUEVA DIRECTIVA..."


def minutos_de_tarea(nombre):
    """Devuelve los minutos de una tarea tipo 'MISIÓN: X (30 min)', o None si no los trae."""
    coincidencia = re.search(r"\((\d+)\s*min\)\s*$", nombre)
    if coincidencia:
        minutos = int(coincidencia.group(1))
        return minutos if minutos > 0 else None
    return None


class CronometroAtompunk:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        
        # Colores estilo Black Ops (Sepia/Cómic Desgastado)
        self.bg_color = "#e5d5b3"  # Papel pergamino viejo
        self.fg_color = "#2b2b2b"  # Tinta negra/gris oscura
        self.border_color = "#1a1a1a" # Borde de viñeta de cómic gruesa
        self.btn_bg = "#d4b886"    # Tono pergamino más oscuro para botones
        self.accent_color = "#8b0000" # Rojo oscuro para detalles o alertas
        
        self.root.config(bg=self.border_color)
        
        # Estado inicial
        self.tiempo = 0
        self.tiempo_restante = 0
        self.corriendo = False
        self.modo_cuenta_regresiva = False
        
        # Marco principal (simulando una viñeta de cómic)
        self.marco = tk.Frame(root, bg=self.bg_color, padx=15, pady=10)
        self.marco.pack(padx=4, pady=4, fill=tk.BOTH, expand=True) # Borde grueso
        
        # Sello / Título
        self.titulo = tk.Label(self.marco, text="== TOP SECRET / CLASSIFIED ==", 
                               font=("Courier New", 12, "bold"), fg=self.fg_color, bg=self.bg_color)
        self.titulo.pack(pady=(0, 10))
        
        # Selector de tareas (Combobox)
        estilo = ttk.Style()
        estilo.theme_use('clam')
        estilo.configure("TCombobox", fieldbackground=self.bg_color, background=self.btn_bg, 
                         foreground=self.fg_color, darkcolor=self.border_color, lightcolor=self.bg_color)
        
        self.tareas = [
            TAREA_LIBRE,
            "MISIÓN: FastAPI (60 min)",
            "MISIÓN: Rec. Facial & Ing. Inversa (60 min)",
            TAREA_NUEVA
        ]
        
        self.selector_tarea = ttk.Combobox(self.marco, values=self.tareas, state="readonly", 
                                           font=("Courier New", 10, "bold"), width=40)
        self.selector_tarea.current(0)
        self.selector_tarea.pack(pady=5)
        self.selector_tarea.bind("<<ComboboxSelected>>", self.seleccionar_tarea)

        # El reloj (Fuente tipo máquina de escribir o gruesa)
        self.reloj = tk.Label(self.marco, text="00:00:00", 
                              font=("Courier New", 40, "bold"), fg=self.fg_color, bg=self.bg_color)
        self.reloj.pack(pady=15)
        
        # Controles
        self.frame_botones = tk.Frame(self.marco, bg=self.bg_color)
        self.frame_botones.pack(pady=5)
        
        # Botones estilo sello o máquina
        self.btn_play_pause = self.crear_boton(self.frame_botones, "[ INICIAR ]", self.toggle)
        self.btn_play_pause.pack(side=tk.LEFT, padx=5)
        
        self.btn_reiniciar = self.crear_boton(self.frame_botones, "[ RESET ]", self.reiniciar)
        self.btn_reiniciar.pack(side=tk.LEFT, padx=5)
        
        self.btn_cerrar = self.crear_boton(self.frame_botones, "[ X ]", self.root.destroy)
        self.btn_cerrar.pack(side=tk.LEFT, padx=5)

        # Eventos para arrastrar la ventana
        self.root.bind("<ButtonPress-1>", self.click_inicial)
        self.root.bind("<B1-Motion>", self.arrastrar)
        
        self.actualizar()

    def crear_boton(self, parent, texto, comando):
        # Botones planos simulando texto entintado en papel
        return tk.Button(parent, text=texto, command=comando,
                         font=("Courier New", 11, "bold"), fg=self.fg_color, bg=self.btn_bg, 
                         activebackground=self.fg_color, activeforeground=self.bg_color,
                         relief=tk.SOLID, bd=1, cursor="hand2")

    def seleccionar_tarea(self, event):
        seleccion = self.selector_tarea.get()
        self.corriendo = False
        self.btn_play_pause.config(text="[ INICIAR ]", fg=self.fg_color)
        self.reloj.config(fg=self.fg_color)
        
        if seleccion == TAREA_NUEVA:
            self.agregar_tarea()
        elif minutos_de_tarea(seleccion):
            self.cargar_cuenta_regresiva(minutos_de_tarea(seleccion))
        else:
            self.cargar_estudio_libre()

    def cargar_estudio_libre(self):
        self.selector_tarea.set(TAREA_LIBRE)
        self.modo_cuenta_regresiva = False
        self.tiempo = 0
        self.actualizar_texto_reloj()

    def cargar_cuenta_regresiva(self, minutos):
        self.modo_cuenta_regresiva = True
        self.tiempo = minutos * 60
        self.tiempo_restante = self.tiempo
        self.actualizar_texto_reloj()

    def agregar_tarea(self):
        nombre = simpledialog.askstring("Archivo Clasificado", "Nombre de la directiva:", parent=self.root)
        minutos = None
        if nombre and nombre.strip():
            nombre = nombre.strip()
            minutos = simpledialog.askinteger("Archivo Clasificado", f"Minutos asignados a '{nombre}':",
                                              parent=self.root, minvalue=1, maxvalue=999)
        if not minutos:
            # Cancelado: volver a Estudio Libre en vez de quedarse en "[+] AÑADIR..."
            self.cargar_estudio_libre()
            return
        nueva_tarea = f"MISIÓN: {nombre} ({minutos} min)"
        if nueva_tarea not in self.tareas:
            self.tareas.insert(-1, nueva_tarea)
            self.selector_tarea.config(values=self.tareas)
        self.selector_tarea.set(nueva_tarea)
        self.cargar_cuenta_regresiva(minutos)

    def toggle(self):
        self.corriendo = not self.corriendo
        if self.corriendo:
            self.btn_play_pause.config(text="[ PAUSAR ]")
        else:
            self.btn_play_pause.config(text="[ REANUDAR ]")

    def reiniciar(self):
        self.corriendo = False
        self.btn_play_pause.config(text="[ INICIAR ]")
        self.reloj.config(fg=self.fg_color)
        if self.modo_cuenta_regresiva:
            self.tiempo_restante = self.tiempo
        else:
            self.tiempo = 0
        self.actualizar_texto_reloj()

    def actualizar_texto_reloj(self):
        if self.modo_cuenta_regresiva:
            t = self.tiempo_restante
        else:
            t = self.tiempo
            
        m, s = divmod(t, 60)
        h, m = divmod(m, 60)
        self.reloj.config(text=f"{h:02d}:{m:02d}:{s:02d}")

    def click_inicial(self, event):
        widget = event.widget
        if not isinstance(widget, tk.Button) and not isinstance(widget, ttk.Combobox):
            self.x = event.x
            self.y = event.y

    def arrastrar(self, event):
        widget = event.widget
        if hasattr(self, 'x') and not isinstance(widget, tk.Button) and not isinstance(widget, ttk.Combobox):
            deltax = event.x - self.x
            deltay = event.y - self.y
            x = self.root.winfo_x() + deltax
            y = self.root.winfo_y() + deltay
            self.root.geometry(f"+{x}+{y}")

    def actualizar(self):
        if self.corriendo:
            if self.modo_cuenta_regresiva:
                if self.tiempo_restante > 0:
                    self.tiempo_restante -= 1
                    self.actualizar_texto_reloj()
                else:
                    self.corriendo = False
                    self.btn_play_pause.config(text="[ INICIAR ]")
                    self.reloj.config(fg=self.accent_color) # El reloj se vuelve rojo al terminar
            else:
                self.tiempo += 1
                self.actualizar_texto_reloj()
                
        self.root.after(1000, self.actualizar)

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("+100+100")
    app = CronometroAtompunk(root)
    root.mainloop()
