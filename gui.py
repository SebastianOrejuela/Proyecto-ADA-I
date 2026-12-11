"""Interfaz gráfica (Tkinter) del gestor de tareas."""

import math
import random
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from avl import factor_equilibrio
from gestor import GestorTareas
from tarea import Tarea

COLOR_PRIORIDAD = {"Alta": "#e5534b", "Media": "#f0a030", "Baja": "#3fa25a"}
DESCRIPCIONES = [
    "Leer capítulo de árboles", "Entregar informe", "Lavar la ropa", "Pagar servicios",
    "Preparar exposición", "Responder correos", "Hacer mercado", "Repasar montículos",
    "Llamar al médico", "Actualizar el CV", "Ir al gimnasio", "Revisar el proyecto",
]


class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestor de tareas – Montículo + Árbol AVL")
        self.geometry("1280x800")
        self.minsize(1000, 650)
        self.gestor = GestorTareas()
        self.resaltado = None          # ID resaltado en los dibujos
        self._construir_interfaz()
        self.actualizar_vista()

    # ------------------------------------------------------------------ interfaz
    def _construir_interfaz(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 14, "bold"))
        estilo.configure("Accion.TButton", padding=6)

        izquierda = ttk.Frame(self, padding=12)
        izquierda.pack(side=tk.LEFT, fill=tk.Y)
        derecha = ttk.Frame(self, padding=(0, 12, 12, 12))
        derecha.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- formulario ---
        ttk.Label(izquierda, text="Nueva tarea", style="Titulo.TLabel").pack(anchor="w")
        form = ttk.Frame(izquierda)
        form.pack(fill=tk.X, pady=(6, 10))
        self.var_id = tk.StringVar()
        self.var_desc = tk.StringVar()
        self.var_prio = tk.StringVar(value="Alta")
        self.var_fecha = tk.StringVar(value=(date.today() + timedelta(days=7)).isoformat())
        filas = [("ID (número)", ttk.Entry(form, textvariable=self.var_id, width=28)),
                 ("Descripción", ttk.Entry(form, textvariable=self.var_desc, width=28)),
                 ("Prioridad", ttk.Combobox(form, textvariable=self.var_prio, width=25,
                                            values=["Alta", "Media", "Baja"], state="readonly")),
                 ("Vence (AAAA-MM-DD)", ttk.Entry(form, textvariable=self.var_fecha, width=28))]
        for fila, (texto, widget) in enumerate(filas):
            ttk.Label(form, text=texto).grid(row=fila * 2, column=0, sticky="w")
            widget.grid(row=fila * 2 + 1, column=0, sticky="we", pady=(0, 6))

        acciones = [
            ("Agregar tarea", self.agregar),
            ("Buscar por ID (AVL)", self.buscar),
            ("Completar tarea por ID", self.completar),
            ("Atender la más prioritaria (heap)", self.atender),
        ]
        for texto, comando in acciones:
            ttk.Button(izquierda, text=texto, command=comando, style="Accion.TButton").pack(fill=tk.X, pady=2)

        ttk.Separator(izquierda).pack(fill=tk.X, pady=12)
        ttk.Label(izquierda, text="Datos de prueba", style="Titulo.TLabel").pack(anchor="w")
        pruebas = [
            ("Cargar ejemplo del enunciado", self.cargar_ejemplo),
            ("Agregar 10 tareas aleatorias", self.aleatorias),
            ("Prueba de equilibrio (IDs 1 a 15 en orden)", self.prueba_equilibrio),
            ("Limpiar todo", self.limpiar),
        ]
        for texto, comando in pruebas:
            ttk.Button(izquierda, text=texto, command=comando).pack(fill=tk.X, pady=2)

        # --- panel derecho ---
        self.lbl_max = ttk.Label(derecha, text="", font=("Segoe UI", 12, "bold"))
        self.lbl_max.pack(anchor="w")
        self.lbl_stats = ttk.Label(derecha, text="")
        self.lbl_stats.pack(anchor="w", pady=(2, 8))

        self.pestanas = ttk.Notebook(derecha)
        self.pestanas.pack(fill=tk.BOTH, expand=True)
        self.canvas_heap = self._crear_canvas("Montículo (heap)")
        self.canvas_avl = self._crear_canvas("Árbol AVL (índice por ID)")

        marco_lista = ttk.Frame(self.pestanas)
        self.pestanas.add(marco_lista, text="Lista de tareas")
        columnas = ("id", "descripcion", "prioridad", "vence")
        self.tabla = ttk.Treeview(marco_lista, columns=columnas, show="headings")
        for col, titulo, ancho in zip(columnas, ("ID", "Descripción", "Prioridad", "Vence"), (70, 420, 100, 110)):
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, anchor="w")
        self.tabla.pack(fill=tk.BOTH, expand=True)
        ttk.Label(marco_lista, text="Ordenadas de la más a la menos prioritaria.").pack(anchor="w", pady=4)

        ttk.Label(derecha, text="Registro de operaciones").pack(anchor="w", pady=(8, 2))
        marco_log = ttk.Frame(derecha)
        marco_log.pack(fill=tk.X)
        self.log = tk.Text(marco_log, height=8, wrap="word", font=("Consolas", 10))
        barra = ttk.Scrollbar(marco_log, command=self.log.yview)
        self.log.configure(yscrollcommand=barra.set, state="disabled")
        self.log.pack(side=tk.LEFT, fill=tk.X, expand=True)
        barra.pack(side=tk.RIGHT, fill=tk.Y)

    def _crear_canvas(self, titulo):
        marco = ttk.Frame(self.pestanas)
        self.pestanas.add(marco, text=titulo)
        canvas = tk.Canvas(marco, background="white", highlightthickness=0)
        bx = ttk.Scrollbar(marco, orient=tk.HORIZONTAL, command=canvas.xview)
        by = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(xscrollcommand=bx.set, yscrollcommand=by.set)
        by.pack(side=tk.RIGHT, fill=tk.Y)
        bx.pack(side=tk.BOTTOM, fill=tk.X)
        canvas.pack(fill=tk.BOTH, expand=True)
        canvas.bind("<Configure>", lambda e: self.dibujar())
        return canvas

    # ------------------------------------------------------------------ utilidades
    def escribir(self, texto):
        self.log.configure(state="normal")
        self.log.insert(tk.END, texto + "\n")
        self.log.see(tk.END)
        self.log.configure(state="disabled")

    def _leer_id(self):
        try:
            valor = int(self.var_id.get().strip())
            if valor <= 0:
                raise ValueError
            return valor
        except ValueError:
            messagebox.showwarning("ID inválido", "Escribe un ID entero positivo.")
            return None

    def _registrar_estructuras(self):
        for linea in self.gestor.indice.registro:
            self.escribir("   AVL: " + linea)
        if self.gestor.cola.registro:
            self.escribir("   Heap: " + "; ".join(self.gestor.cola.registro))

    # ------------------------------------------------------------------ acciones
    def agregar(self):
        id_tarea = self._leer_id()
        if id_tarea is None:
            return
        desc = self.var_desc.get().strip()
        if not desc:
            messagebox.showwarning("Falta la descripción", "Escribe una descripción.")
            return
        try:
            fecha = date.fromisoformat(self.var_fecha.get().strip())
        except ValueError:
            messagebox.showwarning("Fecha inválida", "Usa el formato AAAA-MM-DD, por ejemplo 2026-12-24.")
            return
        try:
            tarea = Tarea(id_tarea, desc, self.var_prio.get(), fecha)
            self.gestor.agregar(tarea)
        except ValueError as e:
            messagebox.showerror("No se pudo agregar", str(e))
            return
        self.escribir(f"Agregada {tarea}")
        self._registrar_estructuras()
        self.resaltado = id_tarea
        self.var_id.set("")
        self.var_desc.set("")
        self.actualizar_vista()

    def buscar(self):
        id_tarea = self._leer_id()
        if id_tarea is None:
            return
        tarea, comparaciones = self.gestor.buscar(id_tarea)
        if tarea:
            self.escribir(f"Búsqueda en el AVL de {id_tarea}: encontrada en {comparaciones} comparaciones -> {tarea}")
            self.resaltado = id_tarea
            self.pestanas.select(1)
        else:
            self.escribir(f"Búsqueda en el AVL de {id_tarea}: no existe ({comparaciones} comparaciones).")
            messagebox.showinfo("No encontrada", f"No hay una tarea con ID {id_tarea}.")
        self.actualizar_vista()

    def completar(self):
        id_tarea = self._leer_id()
        if id_tarea is None:
            return
        tarea = self.gestor.completar(id_tarea)
        if tarea is None:
            messagebox.showinfo("No encontrada", f"No hay una tarea con ID {id_tarea}.")
            return
        self.escribir(f"Completada {tarea}")
        self._registrar_estructuras()
        self.resaltado = None
        self.actualizar_vista()

    def atender(self):
        tarea = self.gestor.atender_mas_prioritaria()
        if tarea is None:
            messagebox.showinfo("Sin tareas", "No hay tareas pendientes.")
            return
        self.escribir(f"Atendida la más prioritaria (extract_max): {tarea}")
        self._registrar_estructuras()
        self.resaltado = None
        self.actualizar_vista()

    def cargar_ejemplo(self):
        self.gestor.cargar_ejemplo()
        self.escribir("Cargado el ejemplo del enunciado (IDs 101, 102 y 103).")
        self.actualizar_vista()

    def aleatorias(self):
        hoy = date.today()
        agregadas = 0
        while agregadas < 10:
            id_tarea = random.randint(1, 999)
            if self.gestor.indice.contiene(id_tarea):
                continue
            self.gestor.agregar(Tarea(id_tarea, random.choice(DESCRIPCIONES),
                                      random.choice(["Alta", "Media", "Baja"]),
                                      hoy + timedelta(days=random.randint(1, 30))))
            agregadas += 1
        self.escribir("Agregadas 10 tareas aleatorias.")
        self.actualizar_vista()

    def prueba_equilibrio(self):
        """Inserta IDs 1..15 en orden: en un ABB normal quedaría una lista de altura 15."""
        self.gestor.limpiar()
        hoy = date.today()
        self.escribir("Prueba de equilibrio: se insertan los IDs 1 a 15 en orden ascendente.")
        for i in range(1, 16):
            self.gestor.agregar(Tarea(i, f"Tarea {i}", ["Alta", "Media", "Baja"][i % 3],
                                      hoy + timedelta(days=i)))
            for linea in self.gestor.indice.registro:
                self.escribir(f"   Insertar {i}: {linea}")
        h = self.gestor.indice.altura()
        self.escribir(f"Resultado: altura del AVL = {h} (un ABB sin balancear tendría altura 15).")
        self.pestanas.select(1)
        self.resaltado = None
        self.actualizar_vista()

    def limpiar(self):
        self.gestor.limpiar()
        self.resaltado = None
        self.escribir("Se borraron todas las tareas.")
        self.actualizar_vista()

    # ------------------------------------------------------------------ vista
    def actualizar_vista(self):
        maxima = self.gestor.mas_prioritaria()
        self.lbl_max.configure(text=f"Tarea más prioritaria: {maxima}" if maxima else "No hay tareas pendientes.")
        n = len(self.gestor)
        alt_heap = math.floor(math.log2(n)) + 1 if n else 0
        self.lbl_stats.configure(text=f"Tareas: {n}    |    Altura del heap: {alt_heap}    |    "
                                      f"Altura del AVL: {self.gestor.indice.altura()}")
        self.tabla.delete(*self.tabla.get_children())
        for t in self.gestor.por_prioridad():
            self.tabla.insert("", tk.END, values=(t.id, t.descripcion, t.prioridad, t.vencimiento.isoformat()))
        self.dibujar()

    def dibujar(self):
        self._dibujar_heap()
        self._dibujar_avl()

    def _nodo(self, canvas, x, y, texto, relleno, abajo=None, borde="#333", ancho=1.5):
        r = 20
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=relleno, outline=borde, width=ancho)
        canvas.create_text(x, y, text=texto, font=("Segoe UI", 10, "bold"))
        if abajo is not None:
            canvas.create_text(x, y + r + 9, text=abajo, font=("Segoe UI", 9), fill="#1d4ed8")

    def _dibujar_heap(self):
        c = self.canvas_heap
        c.delete("all")
        datos = self.gestor.cola.datos
        if not datos:
            c.create_text(20, 20, anchor="nw", text="El montículo está vacío.", font=("Segoe UI", 11))
            return
        niveles = math.floor(math.log2(len(datos))) + 1
        ancho = max(c.winfo_width(), 2 ** (niveles - 1) * 52 + 40)
        alto_nivel = 80
        pos = {}
        for i in range(len(datos)):
            nivel = math.floor(math.log2(i + 1))
            en_nivel = i - (2 ** nivel - 1)
            x = (en_nivel + 0.5) * ancho / 2 ** nivel
            y = 40 + nivel * alto_nivel
            pos[i] = (x, y)
        for i in range(1, len(datos)):
            (x1, y1), (x2, y2) = pos[(i - 1) // 2], pos[i]
            c.create_line(x1, y1, x2, y2, fill="#888")
        for i, t in enumerate(datos):
            x, y = pos[i]
            borde = "#1d4ed8" if t.id == self.resaltado else "#333"
            self._nodo(c, x, y, str(t.id), COLOR_PRIORIDAD[t.prioridad], abajo=f"[{i}]",
                       borde=borde, ancho=3 if t.id == self.resaltado else 1.5)
        y_arr = 40 + niveles * alto_nivel + 10
        c.create_text(20, y_arr, anchor="nw", font=("Consolas", 10),
                      text="Arreglo: [" + ", ".join(str(t.id) for t in datos) + "]")
        leyenda = "Color = prioridad (rojo Alta, naranja Media, verde Baja).  [i] = posición en el arreglo."
        c.create_text(20, y_arr + 22, anchor="nw", font=("Segoe UI", 9), fill="#555", text=leyenda)
        c.configure(scrollregion=(0, 0, ancho, y_arr + 50))

    def _dibujar_avl(self):
        c = self.canvas_avl
        c.delete("all")
        raiz = self.gestor.indice.raiz
        if raiz is None:
            c.create_text(20, 20, anchor="nw", text="El árbol AVL está vacío.", font=("Segoe UI", 11))
            return
        pos, orden = {}, [0]

        def ubicar(n, prof):
            if n is None:
                return
            ubicar(n.izq, prof + 1)
            pos[n] = (orden[0], prof)
            orden[0] += 1
            ubicar(n.der, prof + 1)
        ubicar(raiz, 0)
        sep = max(52, (c.winfo_width() - 40) / max(1, orden[0]))
        coords = {n: (30 + k * sep, 40 + p * 80) for n, (k, p) in pos.items()}
        for n, (x, y) in coords.items():
            for h in (n.izq, n.der):
                if h:
                    c.create_line(x, y, *coords[h], fill="#888")
        for n, (x, y) in coords.items():
            res = n.clave == self.resaltado
            fe = factor_equilibrio(n)
            self._nodo(c, x, y, str(n.clave), "#dbeafe" if not res else "#fde68a",
                       abajo=f"FE {fe:+d}" if fe else "FE 0", borde="#1d4ed8" if res else "#333",
                       ancho=3 if res else 1.5)
        alto = 40 + (self.gestor.indice.altura()) * 80 + 10
        c.create_text(20, alto, anchor="nw", font=("Segoe UI", 9), fill="#555",
                      text="FE = altura(izq) − altura(der). En un AVL todos los FE están entre −1 y +1.")
        c.configure(scrollregion=(0, 0, 60 + orden[0] * sep, alto + 30))


def main():
    Aplicacion().mainloop()


if __name__ == "__main__":
    main()
