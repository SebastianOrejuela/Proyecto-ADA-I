"""Gestor de tareas: une el montículo (prioridad) y el árbol AVL (índice por ID)."""

from datetime import date, timedelta

from avl import ArbolAVL
from monticulo import MonticuloMax
from tarea import Tarea


class GestorTareas:
    def __init__(self):
        self.cola = MonticuloMax()   # tareas ordenadas por prioridad
        self.indice = ArbolAVL()     # tareas indexadas por ID

    def __len__(self):
        return len(self.indice)

    def agregar(self, tarea):
        """Agrega la tarea a las dos estructuras. O(log n)."""
        if self.indice.contiene(tarea.id):
            raise ValueError(f"Ya existe una tarea con ID {tarea.id}.")
        self.indice.insertar(tarea.id, tarea)
        self.cola.insertar(tarea)

    def buscar(self, id_tarea):
        """Busca en el AVL. Devuelve (tarea o None, comparaciones). O(log n)."""
        return self.indice.buscar(id_tarea)

    def completar(self, id_tarea):
        """Marca la tarea como completada: sale del montículo y del AVL. O(log n)."""
        tarea = self.indice.eliminar(id_tarea)
        if tarea is None:
            return None
        self.cola.eliminar(id_tarea)
        return tarea

    def mas_prioritaria(self):
        """Consulta la tarea más urgente sin sacarla. O(1)."""
        return self.cola.ver_max()

    def atender_mas_prioritaria(self):
        """Extrae la tarea más urgente del montículo y la quita del índice. O(log n)."""
        tarea = self.cola.extraer_max()
        if tarea is not None:
            self.indice.eliminar(tarea.id)
        return tarea

    def por_prioridad(self):
        return self.cola.en_orden_de_prioridad()

    def por_id(self):
        return self.indice.inorden()

    def limpiar(self):
        self.cola = MonticuloMax()
        self.indice = ArbolAVL()

    def cargar_ejemplo(self):
        """Las tres tareas del ejemplo del enunciado."""
        hoy = date.today()
        ejemplo = [
            Tarea(101, "Estudiar para el examen", "Alta", hoy + timedelta(days=2)),
            Tarea(102, "Comprar útiles escolares", "Media", hoy + timedelta(days=5)),
            Tarea(103, "Revisar correos electrónicos", "Baja", hoy + timedelta(days=1)),
        ]
        for t in ejemplo:
            if not self.indice.contiene(t.id):
                self.agregar(t)
