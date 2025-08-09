# import pandas as pd
# import networkx as nx
# import matplotlib.pyplot as plt
# def run_pert_from_csv(file_path):
#     df = pd.read_csv(file_path)

#     g = nx.DiGraph()
#     for i, row in df.iterrows():
#         g.add_node(row['Task ID'], duration=row['Duration (months)'])
#         if pd.notna(row['Predecessors']):
#             for pred in row['Predecessors'].split(','):
#                 g.add_edge(pred.strip(), row['Task ID'])

#     # Critical path
#     critical_path = nx.dag_longest_path(g, weight='duration')
#     duration = nx.dag_longest_path_length(g, weight='duration')

#     # Calculate spring layout with more spacing
#     pos = nx.spring_layout(g, k=1.5, iterations=100, seed=42)

#     # Color critical path nodes differently
#     colors = ['skyblue' if node in critical_path else 'lightgray' for node in g.nodes()]

#     # Increase node size for better label fit
#     nx.draw(g, pos, with_labels=False, node_color=colors, node_size=2500, edgecolors='black', linewidths=1)

#     # Custom labels with more readable format
#     labels = {node: f"{node} ({g.nodes[node]['duration']})" for node in g.nodes()}
#     nx.draw_networkx_labels(g, pos, labels, font_size=12, font_weight='bold')

#     # Save the image
#     plt.title("PERT Network (Critical Path in Blue)")
#     plt.axis('off')
#     plt.tight_layout()
#     plt.savefig("static/pert_chart.png")
#     plt.clf()

#     return "static/pert_chart.png", " → ".join(critical_path), duration

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

def run_pert_from_csv(file_path):
    df = pd.read_csv(file_path)
    G = nx.DiGraph()

    # Build the graph
    for _, row in df.iterrows():
        G.add_node(row['Task ID'], duration=row['Duration (months)'])
        if pd.notna(row['Predecessors']):
            for pred in row['Predecessors'].split(','):
                G.add_edge(pred.strip(), row['Task ID'])

    # Identify start and end nodes
    start_nodes = [n for n in G.nodes if G.in_degree(n) == 0]
    end_nodes = [n for n in G.nodes if G.out_degree(n) == 0]

    # Find all paths
    all_paths = []
    for start in start_nodes:
        for end in end_nodes:
            for path in nx.all_simple_paths(G, start, end):
                duration = sum(G.nodes[n]['duration'] for n in path)
                all_paths.append((path, duration))

    all_paths.sort(key=lambda x: x[1], reverse=True)
    critical_path = all_paths[0][0]
    critical_duration = all_paths[0][1]
    normal_paths = [p for p, _ in all_paths[1:]]

    # Draw the graph
    pos = nx.spring_layout(G, seed=42)

    # Nodes: all in skyblue
    nx.draw_networkx_nodes(G, pos, node_color='skyblue', node_size=1000)

    # Edges: blue for critical path, gray otherwise
    edge_colors = []
    for u, v in G.edges():
        if u in critical_path and v in critical_path and critical_path.index(v) == critical_path.index(u) + 1:
            edge_colors.append('blue')
        else:
            edge_colors.append('gray')
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, arrows=True)

    # Labels: node name and duration
    labels = {node: f"{node}\n({G.nodes[node]['duration']})" for node in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels, font_size=10)

    # Save chart
    path = "static/pert_chart.png"
    plt.tight_layout()
    plt.savefig(path)
    plt.clf()

    # Format normal paths
    formatted_normals = [f"{' → '.join(p)} = {d} months" for p, d in all_paths[1:]]

    return path, " → ".join(critical_path), critical_duration, formatted_normals
