from __future__ import annotations

from pathlib import Path

from pyvis.network import Network

from .index import graph_from_data, load_index


def visualize_graph(index_path: Path, out_path: Path) -> None:
    payload = load_index(index_path)
    graph = graph_from_data(payload.get("graph", {}))

    net = Network(height="800px", width="100%", bgcolor="#0f0f0f", font_color="#e6e6e6")
    net.force_atlas_2based(gravity=-50, central_gravity=0.01, spring_length=180)

    for node, data in graph.nodes(data=True):
        label = node
        title = f"{node}<br>type: {data.get('type', 'unknown')}"
        net.add_node(node, label=label, title=title)

    for source, target, data in graph.edges(data=True):
        title = data.get("relation", "")
        net.add_edge(source, target, title=title, label=title)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    net.write_html(str(out_path), open_browser=False, notebook=False)
