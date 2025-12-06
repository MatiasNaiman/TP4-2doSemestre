page_graph = Graph()

with open('RUTA DEL ARCHIVO', 'r') as file:
    next(file)
    for l in file:
        l = l.strip()

        nodo1, nodo2 = (int(v.strip()) for v in l.split(","))

        if not page_graph.vertex_exists(str(nodo1)):
            page_graph.add_vertex(str(nodo1))
        if not page_graph.vertex_exists(str(nodo2)):
            page_graph.add_vertex(str(nodo2))

        page_graph.add_edge(str(nodo1), str(nodo2))