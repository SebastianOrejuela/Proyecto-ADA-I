# Gestor de tareas con montículos y árboles AVL

Proyecto final de **Análisis y Diseño de Algoritmos I** (750008C, grupo 80), Universidad del Valle.

Aplicación de escritorio para gestionar tareas pendientes. Cada tarea tiene un ID único, una descripción, una prioridad (Alta, Media o Baja) y una fecha de vencimiento. Usa dos estructuras de datos:

- **Montículo binario máximo (max-heap):** es la cola de prioridad. La tarea más urgente siempre está en la raíz.
- **Árbol AVL:** es el índice de las tareas por su ID, para buscarlas en O(log n).

**Integrantes:**
- Sebastián Orejuela – 2439875
- Juan Sebastián Valencia – 2439803

## Requisitos

- **Python 3.8 o superior.** No se necesitan librerías externas.
- **Tkinter**, para la interfaz gráfica. Viene incluido con Python en Windows y macOS.
  - En Linux, si no está instalado: `sudo apt install python3-tk`

## Cómo ejecutar el programa

1. Clona el repositorio y entra a la carpeta:

   ```bash
   git clone https://github.com/SebastianOrejuela/Proyecto-ADA-I.git
   cd Proyecto-ADA-I
   ```

   También puedes descargarlo como ZIP desde GitHub (**Code → Download ZIP**) y descomprimirlo.

2. Ejecuta la interfaz gráfica:

   ```bash
   python main.py
   ```

   En Windows, si `python` no funciona, usa `py main.py`. En Linux o macOS puede ser `python3 main.py`.

## Cómo usar la interfaz

| Botón | Qué hace | Estructura | Complejidad |
|---|---|---|---|
| **Agregar tarea** | Inserta la tarea del formulario en las dos estructuras | Heap y AVL | O(log n) |
| **Buscar por ID (AVL)** | Busca la tarea por su ID y muestra cuántas comparaciones hizo | AVL | O(log n) |
| **Completar tarea por ID** | Elimina la tarea del heap y del AVL | Heap y AVL | O(log n) |
| **Atender la más prioritaria (heap)** | Extrae la raíz del heap (`extract_max`) y la quita del AVL | Heap y AVL | O(log n) |
| **Cargar ejemplo del enunciado** | Agrega las tareas 101, 102 y 103 del ejemplo | — | — |
| **Agregar 10 tareas aleatorias** | Llena el sistema con datos de prueba | — | — |
| **Prueba de equilibrio** | Inserta los IDs 1 a 15 en orden y muestra las rotaciones del AVL | AVL | — |
| **Limpiar todo** | Borra todas las tareas | — | — |

Las pestañas muestran:
- **Montículo (heap):** el árbol del montículo, coloreado por prioridad, y su arreglo.
- **Árbol AVL:** el árbol con el factor de equilibrio (FE) de cada nodo.
- **Lista de tareas:** las tareas de la más a la menos prioritaria.

El **registro de operaciones** de abajo muestra cada intercambio del heap y cada rotación del AVL.

## Estructura del proyecto

```text
main.py            Punto de entrada (abre la interfaz)
gui.py             Interfaz gráfica con Tkinter
gestor.py          Une el montículo y el AVL (agregar, buscar, completar, atender)
monticulo.py       Montículo binario máximo (cola de prioridad)
avl.py             Árbol AVL con rotaciones
tarea.py           Clase Tarea y regla de prioridad
test_proyecto.py   Casos de prueba
```

## Estructuras de datos

### Montículo máximo (`monticulo.py`)

Se guarda en un arreglo. Para la posición `i`: padre `(i - 1) // 2`, hijo izquierdo `2i + 1`, hijo derecho `2i + 2`. En clase los arreglos empiezan en 1; aquí empiezan en 0.

**Regla de prioridad:** gana la prioridad más alta. Si dos tareas empatan, gana la que vence antes, y si también empatan, la de ID menor.

| Operación | Cómo funciona | Complejidad |
|---|---|---|
| `insertar` (insert) | Se agrega al final y **flota** mientras sea más urgente que su padre | O(log n) |
| `ver_max` (max) | Devuelve la raíz | O(1) |
| `extraer_max` (extract_max) | El último pasa a la raíz y se **hunde** (`max_heapify`) | O(log n) |
| `eliminar(id)` | Se ubica con un diccionario id → posición, se reemplaza por el último, y este flota o se hunde | O(log n) |
| `construir` (build_max_heap) | `max_heapify` desde `n//2 − 1` hasta la raíz | O(n) |

### Árbol AVL (`avl.py`)

Es un árbol binario de búsqueda ordenado por ID que mantiene **FE = altura(izq) − altura(der)** entre −1 y +1 en todos los nodos. Si un nodo queda con FE = ±2, se rota. Los nombres de las rotaciones siguen las diapositivas de la clase:

| Caso | Situación | Rotación |
|---|---|---|
| 1 | izquierda-izquierda (FE = +2) | simple izquierda (sube el hijo izquierdo) |
| 2 | izquierda-derecha (FE = +2) | doble derecha-izquierda |
| 3 | derecha-izquierda (FE = −2) | doble izquierda-derecha |
| 4 | derecha-derecha (FE = −2) | simple derecha (sube el hijo derecho) |

| Operación | Complejidad |
|---|---|
| Insertar | O(log n) |
| Buscar | O(log n) |
| Eliminar (el nodo con dos hijos se reemplaza por su sucesor) | O(log n) |
| Cada rotación | O(1) |

Como la altura de un AVL es como máximo ≈ 1,44 · log₂ n, todas las operaciones son O(log n), incluso en el peor caso.

## Casos de prueba

Se ejecutan desde la carpeta del proyecto:

```bash
python -m unittest -v
```

| Prueba del enunciado | Qué se verifica |
|---|---|
| **Inserción** | Se insertan 200 tareas con prioridades al azar y salen en orden de prioridad. También el ejemplo 101, 102 y 103, el desempate por fecha y que no se acepte un ID repetido. |
| **Eliminación** | Después de cada `extract_max` y de completar tareas cualesquiera, el montículo sigue cumpliendo su propiedad y el AVL sigue balanceado. |
| **Indexación** | Con 10.000 tareas, 1.000 búsquedas al azar encuentran la tarea correcta con como máximo 1,44 · log₂ n comparaciones y en menos de 1 segundo. |
| **Equilibrio** | Se insertan 1.000 IDs en orden ascendente (el peor caso de un ABB) y el AVL queda balanceado. Con los IDs 1 a 15 la altura es 4. También se prueba el ejercicio AVL de clase (100, 29, 71, …). |
