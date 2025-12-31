from __future__ import annotations

from pathlib import Path

from pyvis.network import Network

from .index import graph_from_data, load_index


def _inject_legend_html(html: str, p25: int, p50: int, p75: int) -> str:
    legend = f"""
<div style="position:fixed;top:16px;left:16px;background:#111;color:#e6e6e6;
padding:10px 12px;border:1px solid #333;border-radius:6px;font:12px/1.4 sans-serif;z-index:9999;">
  <div style="font-weight:700;margin-bottom:6px;">Degree Legend</div>
  <div><span style="display:inline-block;width:10px;height:10px;background:#777777;margin-right:6px;"></span>isolated</div>
  <div><span style="display:inline-block;width:10px;height:10px;background:#5aa9ff;margin-right:6px;"></span>low (<= {p25})</div>
  <div><span style="display:inline-block;width:10px;height:10px;background:#55c271;margin-right:6px;"></span>mid (<= {p50})</div>
  <div><span style="display:inline-block;width:10px;height:10px;background:#f0b429;margin-right:6px;"></span>high (<= {p75})</div>
  <div><span style="display:inline-block;width:10px;height:10px;background:#e74c3c;margin-right:6px;"></span>top</div>
</div>
"""
    if "</body>" in html:
        return html.replace("</body>", legend + "</body>")
    return html + legend


def _fix_layout_html(html: str) -> str:
    html = html.replace("<body>", '<body style="margin:0;background:#0f0f0f;">')
    html = html.replace("height: 800px;", "height: 100vh;")
    html = html.replace("height:800px;", "height:100vh;")
    return html


def visualize_graph(index_path: Path, out_path: Path) -> None:
    payload = load_index(index_path)
    graph = graph_from_data(payload.get("graph", {}))

    net = Network(height="800px", width="100%", bgcolor="#0f0f0f", font_color="#e6e6e6")
    net.force_atlas_2based(gravity=-50, central_gravity=0.01, spring_length=180)

    degrees = dict(graph.degree())
    max_degree = max(degrees.values(), default=1)
    p25 = 1
    p50 = 2
    p75 = 4
    if degrees:
        sorted_degrees = sorted(degrees.values())
        p25 = sorted_degrees[int(0.25 * (len(sorted_degrees) - 1))]
        p50 = sorted_degrees[int(0.50 * (len(sorted_degrees) - 1))]
        p75 = sorted_degrees[int(0.75 * (len(sorted_degrees) - 1))]

    for node, data in graph.nodes(data=True):
        degree = degrees.get(node, 0)
        intensity = degree / max_degree if max_degree else 0.0
        if degree == 0:
            color = "#777777"
        elif degree <= p25:
            color = "#5aa9ff"
        elif degree <= p50:
            color = "#55c271"
        elif degree <= p75:
            color = "#f0b429"
        else:
            color = "#e74c3c"
        label = node
        title = f"{node}<br>type: {data.get('type', 'unknown')}<br>degree: {degree}"
        size = 12 + int(20 * intensity)
        net.add_node(node, label=label, title=title, color=color, size=size)

    for source, target, data in graph.edges(data=True):
        title = data.get("relation", "")
        net.add_edge(source, target, title=title, label=title)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    net.write_html(str(out_path), open_browser=False, notebook=False)
    html = out_path.read_text(encoding="utf-8", errors="ignore")
    html = _fix_layout_html(html)
    html = _inject_legend_html(html, p25, p50, p75)
    out_path.write_text(html, encoding="utf-8")
