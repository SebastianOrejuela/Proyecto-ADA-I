"""Índice de tareas con un árbol AVL ordenado por el ID de la tarea.

Factor de equilibrio: FE(nodo) = altura(subárbol izquierdo) - altura(subárbol derecho).
Un AVL exige -1 <= FE <= 1 en todos los nodos. Si una inserción o eliminación deja
un nodo con FE = +2 o -2, se rota (los nombres siguen las diapositivas de la clase):

    Caso 1 (izquierda-izquierda): rotación simple izquierda  (sube el hijo izquierdo)
    Caso 2 (izquierda-derecha):   rotación doble derecha-izquierda
    Caso 3 (derecha-izquierda):   rotación doble izquierda-derecha
    Caso 4 (derecha-derecha):     rotación simple derecha    (sube el hijo derecho)

Como la altura de un AVL es O(log n), buscar, insertar y eliminar cuestan O(log n)
incluso en el peor caso. Cada rotación cuesta O(1).
"""


class NodoAVL:
    def __init__(self, clave, valor):
        self.clave = clave        # ID de la tarea
        self.valor = valor        # la tarea
        self.izq = None
        self.der = None
        self.altura = 1           # una hoja tiene altura 1


def altura(nodo):
    return nodo.altura if nodo else 0


def factor_equilibrio(nodo):
    return altura(nodo.izq) - altura(nodo.der) if nodo else 0


def _actualizar_altura(nodo):
    nodo.altura = 1 + max(altura(nodo.izq), altura(nodo.der))


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self.tamano = 0
        self.registro = []        # rotaciones hechas en la última operación (para la GUI)

    def __len__(self):
        return self.tamano

    # ---------------- rotaciones ----------------
    def _rot_simple_izquierda(self, x):
        """Caso 1: sube el hijo izquierdo de x. O(1)."""
        hi = x.izq
        x.izq = hi.der
        hi.der = x
        _actualizar_altura(x)
        _actualizar_altura(hi)
        return hi

    def _rot_simple_derecha(self, x):
        """Caso 4: sube el hijo derecho de x. O(1)."""
        hd = x.der
        x.der = hd.izq
        hd.izq = x
        _actualizar_altura(x)
        _actualizar_altura(hd)
        return hd

    def _balancear(self, x):
        """Revisa el FE de x y aplica la rotación que corresponda."""
        _actualizar_altura(x)
        fe = factor_equilibrio(x)
        if fe > 1:                                   # cargado a la izquierda
            if factor_equilibrio(x.izq) >= 0:
                self.registro.append(f"FE({x.clave}) = +2 -> Caso 1: rotación simple izquierda de {x.clave}")
                return self._rot_simple_izquierda(x)
            self.registro.append(f"FE({x.clave}) = +2 -> Caso 2: rotación doble derecha-izquierda de {x.clave}")
            x.izq = self._rot_simple_derecha(x.izq)
            return self._rot_simple_izquierda(x)
        if fe < -1:                                  # cargado a la derecha
            if factor_equilibrio(x.der) <= 0:
                self.registro.append(f"FE({x.clave}) = -2 -> Caso 4: rotación simple derecha de {x.clave}")
                return self._rot_simple_derecha(x)
            self.registro.append(f"FE({x.clave}) = -2 -> Caso 3: rotación doble izquierda-derecha de {x.clave}")
            x.der = self._rot_simple_izquierda(x.der)
            return self._rot_simple_derecha(x)
        return x

    # ---------------- insertar ----------------
    def insertar(self, clave, valor):
        """Inserta como en un ABB y rebalancea de regreso a la raíz. O(log n)."""
        self.registro = []
        self.raiz = self._insertar(self.raiz, clave, valor)
        self.tamano += 1

    def _insertar(self, nodo, clave, valor):
        if nodo is None:
            return NodoAVL(clave, valor)
        if clave < nodo.clave:
            nodo.izq = self._insertar(nodo.izq, clave, valor)
        elif clave > nodo.clave:
            nodo.der = self._insertar(nodo.der, clave, valor)
        else:
            raise ValueError(f"Ya existe una tarea con ID {clave}.")
        return self._balancear(nodo)

    # ---------------- buscar ----------------
    def buscar(self, clave):
        """Devuelve (valor, comparaciones). O(log n)."""
        nodo, comparaciones = self.raiz, 0
        while nodo:
            comparaciones += 1
            if clave == nodo.clave:
                return nodo.valor, comparaciones
            nodo = nodo.izq if clave < nodo.clave else nodo.der
        return None, comparaciones

    def contiene(self, clave):
        return self.buscar(clave)[0] is not None

    # ---------------- eliminar ----------------
    def eliminar(self, clave):
        """Elimina la clave y rebalancea. O(log n). Devuelve el valor eliminado."""
        self.registro = []
        self._eliminado = None
        self.raiz = self._eliminar(self.raiz, clave)
        if self._eliminado is not None:
            self.tamano -= 1
        return self._eliminado

    def _eliminar(self, nodo, clave):
        if nodo is None:
            return None
        if clave < nodo.clave:
            nodo.izq = self._eliminar(nodo.izq, clave)
        elif clave > nodo.clave:
            nodo.der = self._eliminar(nodo.der, clave)
        else:
            if self._eliminado is None:
                self._eliminado = nodo.valor
            if nodo.izq is None:            # hoja o solo hijo derecho
                return nodo.der
            if nodo.der is None:            # solo hijo izquierdo
                return nodo.izq
            # dos hijos: se reemplaza por su sucesor (el menor del subárbol derecho)
            suc = nodo.der
            while suc.izq:
                suc = suc.izq
            nodo.clave, nodo.valor = suc.clave, suc.valor
            nodo.der = self._eliminar(nodo.der, suc.clave)
        return self._balancear(nodo)

    # ---------------- utilidades ----------------
    def inorden(self):
        """Tareas ordenadas por ID. O(n)."""
        res = []

        def rec(n):
            if n:
                rec(n.izq)
                res.append(n.valor)
                rec(n.der)
        rec(self.raiz)
        return res

    def altura(self):
        return altura(self.raiz)

    def esta_balanceado(self):
        """Verifica que todo nodo tenga |FE| <= 1 y alturas correctas (para las pruebas)."""
        def rec(n):
            if n is None:
                return True, 0
            ok_i, h_i = rec(n.izq)
            ok_d, h_d = rec(n.der)
            h = 1 + max(h_i, h_d)
            return ok_i and ok_d and abs(h_i - h_d) <= 1 and n.altura == h, h
        return rec(self.raiz)[0]
