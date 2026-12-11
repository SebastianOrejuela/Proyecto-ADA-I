"""Casos de prueba del enunciado. Ejecutar con:  python -m unittest -v"""

import math
import random
import time
import unittest
from datetime import date, timedelta

from avl import ArbolAVL, factor_equilibrio
from gestor import GestorTareas
from monticulo import MonticuloMax
from tarea import PRIORIDADES, Tarea

HOY = date(2026, 12, 11)


def tarea(i, prioridad="Media", dias=1):
    return Tarea(i, f"Tarea {i}", prioridad, HOY + timedelta(days=dias))


class PruebaInsercion(unittest.TestCase):
    """Prueba de inserción: varias tareas con distintas prioridades salen en el orden correcto."""

    def test_ejemplo_del_enunciado(self):
        g = GestorTareas()
        g.agregar(Tarea(101, "Estudiar para el examen", "Alta", HOY))
        g.agregar(Tarea(102, "Comprar útiles escolares", "Media", HOY))
        g.agregar(Tarea(103, "Revisar correos electrónicos", "Baja", HOY))
        self.assertEqual(g.mas_prioritaria().id, 101)
        self.assertEqual([g.atender_mas_prioritaria().id for _ in range(3)], [101, 102, 103])

    def test_orden_de_extraccion(self):
        g = GestorTareas()
        random.seed(1)
        for i in range(1, 201):
            g.agregar(tarea(i, random.choice(list(PRIORIDADES)), random.randint(1, 60)))
        claves = []
        while len(g):
            claves.append(g.atender_mas_prioritaria().clave_prioridad())
        self.assertEqual(claves, sorted(claves, reverse=True))

    def test_desempate_por_fecha(self):
        g = GestorTareas()
        g.agregar(tarea(1, "Alta", 10))
        g.agregar(tarea(2, "Alta", 3))
        self.assertEqual(g.mas_prioritaria().id, 2)   # misma prioridad: vence antes

    def test_id_repetido(self):
        g = GestorTareas()
        g.agregar(tarea(5))
        with self.assertRaises(ValueError):
            g.agregar(tarea(5))


class PruebaEliminacion(unittest.TestCase):
    """Prueba de eliminación: tras extraer o completar, el montículo sigue siendo válido."""

    def test_extraer_mantiene_monticulo(self):
        h = MonticuloMax()
        random.seed(2)
        for i in range(1, 101):
            h.insertar(tarea(i, random.choice(list(PRIORIDADES)), random.randint(1, 30)))
        for _ in range(60):
            h.extraer_max()
            self.assertTrue(h.es_valido())
        self.assertEqual(len(h), 40)

    def test_completar_tarea_cualquiera(self):
        g = GestorTareas()
        random.seed(3)
        for i in range(1, 101):
            g.agregar(tarea(i, random.choice(list(PRIORIDADES)), random.randint(1, 30)))
        for i in random.sample(range(1, 101), 50):
            self.assertEqual(g.completar(i).id, i)
            self.assertTrue(g.cola.es_valido())
            self.assertTrue(g.indice.esta_balanceado())
            self.assertIsNone(g.buscar(i)[0])
        self.assertEqual(len(g.cola), len(g.indice))

    def test_build_max_heap(self):
        h = MonticuloMax()
        h.construir([tarea(i, random.choice(list(PRIORIDADES)), i) for i in range(1, 51)])
        self.assertTrue(h.es_valido())


class PruebaIndexacion(unittest.TestCase):
    """Prueba de indexación: búsquedas aleatorias en el AVL, rápidas y correctas."""

    def test_busquedas_aleatorias(self):
        g = GestorTareas()
        n = 10000
        ids = random.sample(range(1, 10 ** 6), n)
        for i in ids:
            g.agregar(tarea(i))
        limite = 1.44 * math.log2(n + 2)          # altura máxima de un AVL
        inicio = time.perf_counter()
        for i in random.sample(ids, 1000):
            encontrada, comparaciones = g.buscar(i)
            self.assertEqual(encontrada.id, i)
            self.assertLessEqual(comparaciones, limite)
        duracion = time.perf_counter() - inicio
        self.assertLess(duracion, 1.0)            # 1000 búsquedas en menos de 1 segundo
        self.assertIsNone(g.buscar(0)[0])


class PruebaEquilibrio(unittest.TestCase):
    """Prueba de equilibrio: una secuencia ordenada no degenera el AVL."""

    def test_secuencia_ordenada(self):
        a = ArbolAVL()
        for i in range(1, 1001):
            a.insertar(i, i)
        self.assertTrue(a.esta_balanceado())
        self.assertLessEqual(a.altura(), 1.44 * math.log2(1002))   # un ABB normal tendría altura 1000

    def test_quince_ids_en_orden(self):
        a = ArbolAVL()
        for i in range(1, 16):
            a.insertar(i, i)
        self.assertEqual(a.altura(), 4)
        self.assertEqual(a.raiz.clave, 8)

    def test_ejercicio_avl_de_clase(self):
        # Ejercicio AVL nº1 del campus: 100, 29, 71, 82, 48, 39, 101, 22, 46, 17, 3, 20, 25, 10
        a = ArbolAVL()
        for k in [100, 29, 71, 82, 48, 39, 101, 22, 46, 17, 3, 20, 25, 10]:
            a.insertar(k, k)
        self.assertEqual(a.raiz.clave, 39)
        self.assertTrue(a.esta_balanceado())
        a.eliminar(39)
        a.eliminar(22)
        self.assertTrue(a.esta_balanceado())
        self.assertEqual([t for t in a.inorden()], [3, 10, 17, 20, 25, 29, 46, 48, 71, 82, 100, 101])

    def test_todos_los_fe(self):
        a = ArbolAVL()
        for k in random.sample(range(1000), 300):
            a.insertar(k, k)

        def revisar(n):
            if n:
                self.assertIn(factor_equilibrio(n), (-1, 0, 1))
                revisar(n.izq)
                revisar(n.der)
        revisar(a.raiz)


if __name__ == "__main__":
    unittest.main(verbosity=2)
