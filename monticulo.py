"""Cola de prioridad implementada con un montículo binario máximo (max-heap).

El montículo se guarda en un arreglo (lista de Python). Para el nodo en la
posición i:
    padre(i)  = (i - 1) // 2
    izq(i)    = 2*i + 1
    der(i)    = 2*i + 2
Propiedad del montículo máximo: cada nodo es más urgente (o igual) que sus hijos,
así que la tarea más urgente siempre está en la raíz (posición 0).

Operaciones de cola de prioridad vistas en clase (MIT 6.006, Lecture 4):
insert, max, extract_max, max_heapify y build_max_heap.
(En clase los arreglos empiezan en 1; aquí empiezan en 0, por eso cambian las fórmulas.)

Complejidades (n = número de tareas):
    insertar (insert) .............. O(log n)  (sube por una rama: flotar)
    ver_max (max) .................. O(1)
    extraer_max (extract_max) ...... O(log n)  (baja por una rama: max_heapify)
    eliminar(id) ................... O(log n)  (se ubica con el diccionario de posiciones)
    construir (build_max_heap) ..... O(n)
"""


class MonticuloMax:
    def __init__(self):
        self.datos = []          # arreglo del montículo
        self.posicion = {}       # id de tarea -> índice en el arreglo
        self.registro = []       # pasos de la última operación (para la GUI)

    def __len__(self):
        return len(self.datos)

    def esta_vacio(self):
        return len(self.datos) == 0

    # ---------------- operaciones auxiliares ----------------
    @staticmethod
    def _padre(i):
        return (i - 1) // 2

    @staticmethod
    def _izq(i):
        return 2 * i + 1

    @staticmethod
    def _der(i):
        return 2 * i + 2

    def _intercambiar(self, i, j):
        self.datos[i], self.datos[j] = self.datos[j], self.datos[i]
        self.posicion[self.datos[i].id] = i
        self.posicion[self.datos[j].id] = j
        self.registro.append(f"Intercambio {self.datos[j].id} <-> {self.datos[i].id}")

    def _flotar(self, i):
        """Sube el elemento i mientras sea más urgente que su padre."""
        while i > 0:
            p = self._padre(i)
            if self.datos[i].es_mas_urgente_que(self.datos[p]):
                self._intercambiar(i, p)
                i = p
            else:
                break

    def _hundir(self, i):
        """max_heapify: baja el elemento i mientras algún hijo sea más urgente."""
        n = len(self.datos)
        while True:
            mayor = i
            iz, de = self._izq(i), self._der(i)
            if iz < n and self.datos[iz].es_mas_urgente_que(self.datos[mayor]):
                mayor = iz
            if de < n and self.datos[de].es_mas_urgente_que(self.datos[mayor]):
                mayor = de
            if mayor == i:
                break
            self._intercambiar(i, mayor)
            i = mayor

    # ---------------- operaciones públicas ----------------
    def insertar(self, tarea):
        """Agrega la tarea al final del arreglo y la hace flotar. O(log n)."""
        self.registro = [f"Insertar {tarea.id} en la posición {len(self.datos)}"]
        self.datos.append(tarea)
        self.posicion[tarea.id] = len(self.datos) - 1
        self._flotar(len(self.datos) - 1)

    def ver_max(self):
        """Devuelve la tarea más urgente sin sacarla. O(1)."""
        return None if self.esta_vacio() else self.datos[0]

    def extraer_max(self):
        """Saca la tarea más urgente (la raíz). O(log n)."""
        if self.esta_vacio():
            return None
        self.registro = []
        return self._eliminar_en(0)

    def eliminar(self, id_tarea):
        """Elimina la tarea con ese id, esté donde esté. O(log n)."""
        if id_tarea not in self.posicion:
            return None
        self.registro = []
        return self._eliminar_en(self.posicion[id_tarea])

    def _eliminar_en(self, i):
        ultimo = len(self.datos) - 1
        tarea = self.datos[i]
        if i != ultimo:
            self._intercambiar(i, ultimo)   # se pone el último en el hueco
        self.datos.pop()
        del self.posicion[tarea.id]
        if i < len(self.datos):
            # el que quedó en i puede tener que subir o bajar
            self._flotar(i)
            self._hundir(i)
        self.registro.insert(0, f"Eliminar {tarea.id}")
        return tarea

    def construir(self, tareas):
        """build_max_heap: arma el montículo con una lista de tareas. O(n).

        Se aplica max_heapify desde el último nodo interno (n//2 - 1) hasta la raíz.
        """
        self.datos = list(tareas)
        self.posicion = {t.id: i for i, t in enumerate(self.datos)}
        self.registro = [f"build_max_heap con {len(self.datos)} tareas"]
        for i in range(len(self.datos) // 2 - 1, -1, -1):
            self._hundir(i)

    def es_valido(self):
        """Verifica la propiedad del montículo (para las pruebas)."""
        for i in range(1, len(self.datos)):
            if self.datos[i].es_mas_urgente_que(self.datos[self._padre(i)]):
                return False
        return all(self.posicion[t.id] == k for k, t in enumerate(self.datos))

    def en_orden_de_prioridad(self):
        """Lista de tareas de la más a la menos urgente (sin modificar el montículo)."""
        return sorted(self.datos, key=lambda t: t.clave_prioridad(), reverse=True)
