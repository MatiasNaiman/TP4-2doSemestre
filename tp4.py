from graphClass import Graph
from collections import deque
from typing import Dict, Tuple, List
import time
import random


def cargar_grafo_dirigido(filename) -> Graph:
    #Esta funcion es a partir de la base del tp4.py cargado y lee el archivo y crea un grafo dirigido
    page_graph = Graph()

    with open(filename, 'r') as file:
        for l in file:
            if "# FromNodeId	ToNodeId" in l:
                break
        for l in file:
            if not l:
                break
            edge = tuple(int(v.replace("\n", "").replace("\t", "")) for v in l.split())
            for v in edge:
                if not page_graph.vertex_exists(v):
                    page_graph.add_vertex(str(v))
            page_graph.add_edge(str(edge[0]), str(edge[1]))
    return page_graph

def cargar_grafo_no_dirigido(filename) -> Graph:
    #Esta funcion lee el archivo y crea un grafo no dirigido agregando aristas en ambas direcciones
    page_graph = Graph()

    with open(filename, "r") as file:
        for l in file:
            if "# FromNodeId	ToNodeId" in l:
                break
        for l in file:
            if not l.strip():
                continue
            parts = l.split() # Separo(\t o \n) cada línea en partes
            if len(parts) < 2:
                continue
            v1, v2 = parts[0], parts[1]
            if not page_graph.vertex_exists(v1):
                page_graph.add_vertex(v1)
            if not page_graph.vertex_exists(v2):
                page_graph.add_vertex(v2)
            page_graph.add_edge(v1, v2)
            page_graph.add_edge(v2, v1) #Agrego una arista en la otra direccion para que el grafo sea no dirigido
    return page_graph

def shortest_paths_from(g: Graph, start: str) -> Dict[str, int]:
    """Return shortest path distances from *start* to all reachable vertices."""
    visited = {start}
    dist = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for neighbor in g.get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                dist[neighbor] = dist[current] + 1
                queue.append(neighbor)

    return dist

def cant_componentes_conexas(g: Graph) -> Tuple[int, int]:
    #Calculo componentes conexas usando el grafo como uno no dirigido

    # Construir adyacencias no dirigidas
    no_dirigido = {vertice: set() for vertice in g._graph}
    for vertice, data in g._graph.items():
        for vecino in data['neighbors']:
            no_dirigido[vertice].add(vecino)
            no_dirigido.setdefault(vecino, set()).add(vertice)

    visited = set()
    cant = 0
    largest = 0

    for vertex in no_dirigido:
        if vertex not in visited: #arranca a contar una nueva componente conexa
            cant += 1
            size = 0
            queue = deque([vertex])
            visited.add(vertex)
            while queue:
                current = queue.popleft()
                size += 1
                for neighbor in no_dirigido[current]:
                        if neighbor not in visited:
                            visited.add(neighbor)
                            queue.append(neighbor)
            largest = max(largest, size)

    return cant, largest

def estimar_caminos_min(g: Graph, sample: int = 10) -> Tuple[float, float]:
    vertices = list(g._graph.keys())
    sample_vertices = vertices[:sample]
    tiempos: List[float] = []

    for v in sample_vertices:
        start = time.perf_counter()
        shortest_paths_from(g, v)
        tiempos.append(time.perf_counter() - start)

    prom = sum(tiempos) / len(tiempos)
    est_total = prom * len(vertices) / 3600 / 24
    return prom, est_total

def contar_triangulos(g: Graph) -> int:
    adya_salida: Dict[str, set[str]] = {v: set(g.get_neighbors(v)) for v in g._graph} #set de vecinos
    adya_entrada: Dict[str, set[str]] = {v: set() for v in g._graph} #set de vecinos entrantes

    for v in adya_salida:
        for u in adya_salida[v]:
            adya_entrada[u].add(v)

    triangulos = 0
    for v in adya_salida:
        for u in adya_salida[v]:
            comunes = adya_salida[u].intersection(adya_entrada[v])
            triangulos += len(comunes)

    return triangulos // 3

def calcular_diametro(g: Graph) -> int:
    adya: Dict[str, set[str]] = {v: set(g.get_neighbors(v)) for v in g._graph}
    for v in list(g._graph):
        for w in g.get_neighbors(v):
            adya.setdefault(w, set()).add(v)

    if not adya:
        return 0

    def bfs_farthest(origen: str) -> Tuple[str, int]:
        visitados = {origen}
        dist = {origen: 0}
        q = deque([origen])
        while q:
            actual = q.popleft()
            for vecino in adya[actual]:
                if vecino not in visitados:
                    visitados.add(vecino)
                    dist[vecino] = dist[actual] + 1
                    q.append(vecino)
        return max(dist, key=dist.get), dist[max(dist, key=dist.get)]

    extremo, _ = bfs_farthest(next(iter(adya)))
    _, diametro = bfs_farthest(extremo)
    return diametro

def pagerank(g: Graph, cant_caminatas: int = 1000, largo_camino: int = 40, damping: float = 0.85) -> Dict[str, float]:
    #Calcula PageRank mediante caminatas aleatorias.

    vertices: List[str] = list(g._graph.keys())
    if not vertices:
        return {}

    conteos: Dict[str, int] = {v: 0 for v in vertices}
    for x in range(cant_caminatas):
        actual = random.choice(vertices)
        for x in range(largo_camino):
            conteos[actual] += 1
            if random.random() > damping or not g.get_neighbors(actual):
                actual = random.choice(vertices)
            else:
                vecinos = g.get_neighbors(actual)
                actual = random.choice(vecinos)

    pasos_totales = cant_caminatas * largo_camino
    return {v: conteos[v] / pasos_totales for v in vertices}


def longitud_ciclo_mas_largo(g: Graph, limite: int = 10) -> int:
    #Devuelve la longitud del ciclo más largo.

    max_len = 0
    vertices = list(g._graph.keys())

    for inicio in vertices:
        stack: list[tuple[str, list[str]]] = [(inicio, [inicio])]
        while stack:
            actual, camino = stack.pop()
            for vecino in g.get_neighbors(actual):
                if vecino == inicio and len(camino) > 1:
                    max_len = max(max_len, len(camino))
                elif vecino not in camino and len(camino) < limite:
                    stack.append((vecino, camino + [vecino]))

    return max_len

def coeficiente_clustering(g: Graph) -> float:

    adya_salida: Dict[str, set[str]] = {v: set(g.get_neighbors(v)) for v in g._graph}
    adya_entrada: Dict[str, set[str]] = {v: set() for v in g._graph}
    for v in adya_salida:
        for u in adya_salida[v]:
            adya_entrada[u].add(v)

    suma = 0.0
    cuenta = 0
    for v in g._graph:
        vecinos = adya_salida[v] | adya_entrada[v]
        q = len(vecinos)
        if q < 2:
            continue
        posibles = q * (q - 1)
        cerrados = 0
        for u in vecinos:
            for w in vecinos:
                if u == w:
                    continue
                if w in adya_salida[u]:
                    cerrados += 1
        suma += cerrados / posibles
        cuenta += 1

    return suma / cuenta if cuenta else 0.0

def main() -> None:
    g = cargar_grafo_dirigido("graph.csv")
    g_no_dirigido = cargar_grafo_no_dirigido("graph.csv")

    cant_conexas, conexa_max = cant_componentes_conexas(g_no_dirigido)
    print("1)")
    print("Componente debilmente conexa mas grande:", conexa_max)
    print("Cantidad de componentes debilmente conexas:", cant_conexas)

    prom, estimacion = estimar_caminos_min(g_no_dirigido)
    print("2)")
    print("O(V + E) --> O(n^2)")
    print(f"Tiempo BFS(en 10 vertices) aprox: {prom:.2f} s")
    print(f"Estimacion del Tiempo en recorrer el camino minimo: {estimacion:.2f} dias")

    print("3)")
    print(f"Cantidad de triángulos: {contar_triangulos(g)}")

    print("4)")
    diametro = calcular_diametro(g)
    print("Diametro del grafo:", diametro)

    print("5)")
    print("Pagerank de los 10 vertices con mayor puntaje:")
    pr = pagerank(g, cant_caminatas=2000, largo_camino=50)
    top = sorted(pr.items(), key=lambda x: x[1], reverse=True)[:10]
    for v, score in top:
        print(f"{v}: {score:.5f}")


    print("\n6)")
    #print(f"Circunferencia del grafo: {longitud_ciclo_mas_largo(g)}")

    print("PUNTOS EXTRA:\n")
    print("Coeficiente de clustering del grafo:", coeficiente_clustering(g))

if __name__ == "__main__":
    main()