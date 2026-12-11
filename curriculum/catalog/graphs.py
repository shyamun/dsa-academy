from curriculum.schema import domain, module, t

DOMAIN = domain(
    "graphs", "Graphs",
    summary="Representing networks and searching them: traversal, ordering, connectivity, shortest paths and flows.",
    icon="mdi6.graph-outline", color="#8B5CF6",
    modules=[
        module("graph_basics", "Graph Fundamentals", "intermediate", [
            t("graph_representation", "Graph Representations",
              "Adjacency lists, adjacency matrices and edge lists, and when to use each."),
            t("bfs", "Breadth-First Search",
              "Exploring level by level with a queue, and shortest paths in unweighted graphs."),
            t("dfs", "Depth-First Search",
              "Recursive and iterative DFS, discovery and finish order, and connected components."),
            t("grid_graphs", "Grids as Graphs",
              "Treating a 2-D grid as a graph: flood fill, counting islands and shortest paths through a maze."),
        ], summary="Vertices, edges and the two basic ways to explore them."),
        module("graph_algorithms", "Core Graph Algorithms", "intermediate", [
            t("topological_sort", "Topological Sort",
              "Ordering a directed acyclic graph with Kahn's algorithm or DFS, and detecting cycles on the way."),
            t("union_find", "Union-Find",
              "Disjoint sets with path compression and union by rank for dynamic connectivity."),
            t("cycle_detection", "Cycle Detection",
              "Finding cycles in directed and undirected graphs with DFS colouring and union-find."),
            t("bipartite", "Bipartite Graphs",
              "Two-colouring a graph with BFS or DFS, and what bipartiteness tells you."),
        ], summary="Ordering, connectivity and structure checks used everywhere."),
        module("shortest_paths", "Shortest Paths", "advanced", [
            t("dijkstra", "Dijkstra's Algorithm",
              "Single-source shortest paths with non-negative weights using a priority queue."),
            t("bellman_ford", "Bellman–Ford",
              "Shortest paths with negative edge weights, and detecting negative cycles."),
            t("floyd_warshall", "Floyd–Warshall", "All-pairs shortest paths by dynamic programming in O(V³)."),
            t("zero_one_bfs", "0-1 BFS", "Shortest paths when every edge weighs 0 or 1, using a deque."),
        ], summary="Cheapest routes in weighted graphs."),
        module("advanced_graphs", "Spanning Trees and Advanced Graphs", "advanced", [
            t("minimum_spanning_tree", "Minimum Spanning Trees",
              "Kruskal's and Prim's algorithms and the cut property that makes them correct."),
            t("scc", "Strongly Connected Components", "Kosaraju's and Tarjan's algorithms for directed graphs."),
            t("bridges_articulation", "Bridges and Articulation Points",
              "Finding the edges and vertices whose removal disconnects a graph, using DFS low-link values."),
            t("max_flow", "Maximum Flow", "Ford–Fulkerson and Edmonds–Karp, and the max-flow min-cut theorem."),
        ], summary="Connecting everything cheaply, and deeper structure in directed graphs."),
    ],
)
