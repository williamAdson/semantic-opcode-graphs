import json
import argparse
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import os
import numpy as np
from typing import Dict, Any, Tuple, List, Set, Optional
from collections import deque
import warnings
warnings.filterwarnings('ignore')

# =====================================================
# OPTIMIZED FIBONACCI SPIRAL CFG FOR LARGE GRAPHS
# =====================================================

plt.rcParams.update(plt.rcParamsDefault)
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['path.simplify'] = True
plt.rcParams['path.simplify_threshold'] = 0.1
plt.rcParams['agg.path.chunksize'] = 10000

class FibonacciStyle:
    BG_COLOR = 'white'
    NODE_COLORS = {
        'default': '#3b82f6', 'call': '#ef4444', 'storage': '#f59e0b',
        'jump': '#8b5cf6', 'terminal': '#10b981'
    }
    EDGE_COLORS = {
        'SEQUENTIAL': '#3b82f6', 'JUMP_STATIC': '#8b5cf6', 
        'JUMP_DYNAMIC': '#ec4899', 'JUMPI_TRUE': '#10b981',
        'JUMPI_FALSE': '#ef4444', 'DATA_DEP': '#f59e0b',
        'CALL_EFFECT': '#06b6d4'
    }
    # Optimized sizes for large graphs
    NODE_SIZE = 0.25  # Smaller nodes
    SCALE_FACTOR = 0.45
    ANGLE_OFFSET = np.pi * (3 - np.sqrt(5))
    MIN_DISTANCE = 0.8  # Smaller minimum distance
    
    # Performance optimizations
    EDGE_OPACITY_SEQUENTIAL = 0.6
    EDGE_OPACITY_JUMP = 0.4
    MAX_EDGES_TO_DRAW = 5000  # Limit edges for performance
    SAMPLE_EDGES = False  # Set to True for very large graphs
    
    # Visual options
    SHOW_NODE_IDS = False
    HIGHLIGHT_CYCLES = True
    SHOW_BFS_LEVELS = False

def build_graph(semo: Dict[str, Any]) -> nx.DiGraph:
    """Optimized graph building"""
    G = nx.DiGraph()
    
    min_pc = float('inf')
    entry_node = None
    
    # Batch add nodes
    nodes_data = []
    for node in semo.get("nodes", []):
        nid = node["id"]
        opcode = node.get("opcode", "UNK")
        pc = node.get("pc", 0)
        features = node.get("features", {})
        
        node_type = "default"
        for ftype, key in [("terminal", "is_terminal"), ("call", "is_call"), 
                          ("storage", "is_storage"), ("jump", "is_jump")]:
            if features.get(key, 0):
                node_type = ftype
                break
        
        nodes_data.append((nid, {"label": f"{opcode}\n{pc}", "type": node_type, "pc": pc}))
        
        if pc < min_pc:
            min_pc = pc
            entry_node = nid
    
    G.add_nodes_from(nodes_data)
    
    # Batch add edges
    edges_data = []
    for edge in semo.get("edges", []):
        if len(edge) == 3:
            edges_data.append((edge[0], edge[1], {"type": edge[2]}))
    
    G.add_edges_from(edges_data)
    G.graph['entry'] = entry_node
    
    return G

def compute_bfs_levels(G: nx.DiGraph) -> Dict[int, int]:
    """Optimized BFS levels computation"""
    entry = G.graph['entry']
    levels = {node: float('inf') for node in G.nodes()}
    levels[entry] = 0
    
    # Use deque for efficient BFS
    queue = deque([entry])
    visited = {entry}
    
    while queue:
        current = queue.popleft()
        current_level = levels[current]
        
        for successor in G.successors(current):
            if successor not in visited:
                visited.add(successor)
                levels[successor] = current_level + 1
                queue.append(successor)
            elif levels[successor] > current_level + 1:
                levels[successor] = current_level + 1
    
    # Handle unreachable nodes efficiently
    reachable_levels = [l for l in levels.values() if l != float('inf')]
    if reachable_levels:
        max_level = max(reachable_levels)
        for node in G.nodes():
            if levels[node] == float('inf'):
                levels[node] = max_level + 1
    
    return levels

def find_cycles_fast(G: nx.DiGraph) -> Set[Tuple[int, int]]:
    """Fast cycle detection - limit to first N cycles for performance"""
    cycles = set()
    try:
        # Limit cycle detection for large graphs
        cycle_gen = nx.simple_cycles(G)
        cycle_count = 0
        max_cycles = 50  # Limit cycles to detect
        
        for cycle in cycle_gen:
            for i in range(len(cycle)):
                src = cycle[i]
                dst = cycle[(i + 1) % len(cycle)]
                cycles.add((src, dst))
            cycle_count += 1
            if cycle_count >= max_cycles:
                break
    except Exception:
        pass
    
    return cycles

def fibonacci_spiral_layout_fast(G: nx.DiGraph) -> Dict[int, Tuple[float, float]]:
    """Optimized spiral layout with vectorized operations"""
    levels = compute_bfs_levels(G)
    
    # Sort nodes efficiently
    nodes_list = list(G.nodes(data=True))
    
    def sort_key(item):
        node, data = item
        type_priority = {'terminal': 5, 'call': 4, 'jump': 3, 'storage': 2, 'default': 1}
        return (levels[node], data.get('pc', 0), type_priority.get(data.get('type', 'default'), 0))
    
    nodes_sorted = sorted(nodes_list, key=sort_key)
    
    n_nodes = len(nodes_sorted)
    
    # Vectorized position calculation
    indices = np.arange(n_nodes)
    radii = FibonacciStyle.SCALE_FACTOR * np.sqrt(indices + 1)
    angles = indices * FibonacciStyle.ANGLE_OFFSET
    
    xs = radii * np.cos(angles)
    ys = radii * np.sin(angles)
    
    # Apply spacing adjustments efficiently
    pos = {}
    for i, (node, _) in enumerate(nodes_sorted):
        x, y = xs[i], ys[i]
        
        # Check nearby nodes for spacing (optimized check)
        if i > 0:
            for j in range(max(0, i-5), i):
                prev_x, prev_y = xs[j], ys[j]
                dx = x - prev_x
                dy = y - prev_y
                dist = dx*dx + dy*dy
                if dist < FibonacciStyle.MIN_DISTANCE * FibonacciStyle.MIN_DISTANCE:
                    current_radius = np.sqrt(x*x + y*y)
                    new_radius = current_radius + (np.sqrt(FibonacciStyle.MIN_DISTANCE*FibonacciStyle.MIN_DISTANCE) - np.sqrt(dist)) * 0.5
                    if current_radius > 0:
                        scale = new_radius / current_radius
                        x = x * scale
                        y = y * scale
        
        pos[node] = (x, y)
    
    return pos

def draw_optimized_curve(ax, x1, y1, x2, y2, color, is_sequential=False, is_cycle=False):
    """Optimized curve drawing with fewer points for large graphs"""
    
    # Reduce number of points for performance
    n_points = 30 if is_sequential else 20
    
    dist = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    if is_cycle:
        offset = min(0.6, dist * 0.3)
        line_style = '-'
        line_width = 1.5
        alpha = 0.8
    elif is_sequential:
        offset = min(0.2, dist * 0.15)
        line_style = '-'
        line_width = 1.0
        alpha = FibonacciStyle.EDGE_OPACITY_SEQUENTIAL
    else:
        offset = min(0.5, dist * 0.25)
        line_style = '--'
        line_width = 0.8
        alpha = FibonacciStyle.EDGE_OPACITY_JUMP
    
    # Simple quadratic Bezier curve
    dx = x2 - x1
    dy = y2 - y1
    perp_x = -dy / dist if dist > 0 else 0
    perp_y = dx / dist if dist > 0 else 0
    
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    ctrl_x = mid_x + perp_x * offset
    ctrl_y = mid_y + perp_y * offset
    
    t = np.linspace(0, 1, n_points)
    xs = (1-t)**2 * x1 + 2*(1-t)*t * ctrl_x + t**2 * x2
    ys = (1-t)**2 * y1 + 2*(1-t)*t * ctrl_y + t**2 * y2
    
    ax.plot(xs, ys, color=color, lw=line_width, alpha=alpha, 
            linestyle=line_style, zorder=1, solid_capstyle='round', 
            rasterized=False)
    
    # Only add arrow if distance is significant
    if dist > 0.3 and not is_cycle:
        dx_end = xs[-1] - xs[-2]
        dy_end = ys[-1] - ys[-2]
        if dx_end != 0 or dy_end != 0:
            angle = np.arctan2(dy_end, dx_end)
            arrow_size = 0.08
            
            arrow_x = xs[-1] - arrow_size * np.cos(angle)
            arrow_y = ys[-1] - arrow_size * np.sin(angle)
            
            ax.arrow(arrow_x, arrow_y, 
                    arrow_size * 0.5 * np.cos(angle), 
                    arrow_size * 0.5 * np.sin(angle),
                    head_width=0.05, head_length=0.08, fc=color, ec=color,
                    alpha=alpha, lw=0.3, zorder=1, length_includes_head=True)

def render_optimized_cfg(G: nx.DiGraph, title: str):
    """Optimized rendering for large graphs"""
    
    fig = plt.figure(figsize=(20, 20), facecolor=FibonacciStyle.BG_COLOR)
    fig.patch.set_facecolor(FibonacciStyle.BG_COLOR)
    ax = fig.add_subplot(111, facecolor=FibonacciStyle.BG_COLOR)
    ax.set_facecolor(FibonacciStyle.BG_COLOR)
    
    # Get positions and metadata
    print("  Computing layout...")
    pos = fibonacci_spiral_layout_fast(G)
    levels = compute_bfs_levels(G)
    
    # Optional cycle detection (skip if too large)
    cycles = set()
    if FibonacciStyle.HIGHLIGHT_CYCLES and len(G.nodes()) < 200:
        print("  Detecting cycles...")
        cycles = find_cycles_fast(G)
    
    # Prepare edges with priority
    edges_by_priority = {'cycle': [], 'sequential': [], 'jump': [], 'other': []}
    
    # Limit edges to draw for performance
    edges_to_draw = list(G.edges(data=True))
    if FibonacciStyle.SAMPLE_EDGES and len(edges_to_draw) > FibonacciStyle.MAX_EDGES_TO_DRAW:
        import random
        edges_to_draw = random.sample(edges_to_draw, FibonacciStyle.MAX_EDGES_TO_DRAW)
        print(f"  Sampled {len(edges_to_draw)} edges for performance")
    
    print(f"  Processing {len(edges_to_draw)} edges...")
    for src, dst, edge_data in edges_to_draw:
        edge_type = edge_data.get('type', 'SEQUENTIAL')
        is_cycle = (src, dst) in cycles or (dst, src) in cycles
        
        if is_cycle:
            edges_by_priority['cycle'].append((src, dst, edge_type))
        elif edge_type == 'SEQUENTIAL':
            edges_by_priority['sequential'].append((src, dst, edge_type))
        elif 'JUMP' in edge_type:
            edges_by_priority['jump'].append((src, dst, edge_type))
        else:
            edges_by_priority['other'].append((src, dst, edge_type))
    
    # Draw edges
    print("  Drawing edges...")
    for category in ['sequential', 'jump', 'other', 'cycle']:
        for src, dst, edge_type in edges_by_priority[category]:
            if src in pos and dst in pos:
                x1, y1 = pos[src]
                x2, y2 = pos[dst]
                color = FibonacciStyle.EDGE_COLORS.get(edge_type, '#6b7280')
                is_sequential = (category == 'sequential')
                is_cycle = (category == 'cycle')
                draw_optimized_curve(ax, x1, y1, x2, y2, color, is_sequential, is_cycle)
    
    # Draw nodes
    print("  Drawing nodes...")
    for node, attrs in G.nodes(data=True):
        if node not in pos:
            continue
            
        x, y = pos[node]
        node_type = attrs.get('type', 'default')
        color = FibonacciStyle.NODE_COLORS.get(node_type, FibonacciStyle.NODE_COLORS['default'])
        level = levels[node]
        
        # Smaller node size for large graphs
        size_multiplier = 1.0 if level == 0 else 0.9
        node_size = FibonacciStyle.NODE_SIZE * size_multiplier
        
        circle = plt.Circle((x, y), node_size, fc=color, 
                           ec='black', lw=1, alpha=0.9, zorder=2)
        ax.add_patch(circle)
        
        # Smaller inner circle
        inner_size = node_size * 0.65
        inner = plt.Circle((x, y), inner_size, fc='white', alpha=0.9, zorder=3)
        ax.add_patch(inner)
        
        # Smaller font for large graphs
        font_size = 8 if level == 0 else 7
        font_weight = 'bold' if level == 0 else 'normal'
        
        ax.text(x, y, attrs["label"], fontsize=font_size, ha="center", va="center",
               fontweight=font_weight, color='black', zorder=4)
    
    # Highlight entry node
    entry = G.graph['entry']
    if entry in pos:
        x, y = pos[entry]
        ring = plt.Circle((x, y), FibonacciStyle.NODE_SIZE * 1.2, 
                         fc='none', ec='gold', lw=2, alpha=0.8, zorder=5)
        ax.add_patch(ring)
    
    # Simplified title and stats
    ax.set_title(f"{title}\n{len(G.nodes())} nodes | {len(G.edges())} edges", 
                fontsize=20, fontweight="bold", color='black', pad=20)
    
    # Simplified legends (fewer items)
    edge_handles = []
    for etype in ['SEQUENTIAL', 'JUMP_STATIC', 'JUMPI_TRUE', 'JUMPI_FALSE']:
        color = FibonacciStyle.EDGE_COLORS.get(etype, '#6b7280')
        linestyle = '-' if etype == 'SEQUENTIAL' else '--'
        edge_handles.append(Line2D([0], [0], color=color, lw=1.5, 
                                   linestyle=linestyle, label=etype))
    
    node_handles = []
    for ntype in ['call', 'storage', 'jump', 'terminal']:
        color = FibonacciStyle.NODE_COLORS.get(ntype, '#3b82f6')
        node_handles.append(Line2D([0], [0], marker='o', color='w', markerfacecolor=color,
                                   markersize=8, label=ntype.upper()))
    
    if edge_handles:
        leg1 = ax.legend(handles=edge_handles, title="EDGE TYPES", 
                         loc='center left', bbox_to_anchor=(1.05, 0.5), 
                         frameon=True, fancybox=False, facecolor='white', 
                         edgecolor='#cccccc', fontsize=8)
        ax.add_artist(leg1)
    
    if node_handles:
        leg2 = ax.legend(handles=node_handles, title="NODE TYPES", 
                         loc='upper left', bbox_to_anchor=(1.05, 0.85), 
                         frameon=True, fancybox=False, facecolor='white', 
                         edgecolor='#cccccc', fontsize=8)
    
    # Set limits
    all_points = np.array(list(pos.values()))
    if len(all_points) > 0:
        max_coord = np.max(np.abs(all_points)) + 2.0
        ax.set_xlim(-max_coord - 0.5, max_coord + 2.5)
        ax.set_ylim(-max_coord - 0.5, max_coord + 0.5)
    
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    return fig

def main():
    parser = argparse.ArgumentParser(description="🚀 Optimized Fibonacci Spiral CFG")
    parser.add_argument("--json", required=True, help="Path to JSON file")
    parser.add_argument("--name", required=True, help="Output filename")
    parser.add_argument("--format", default="png", choices=["png", "svg"])
    parser.add_argument("--title", default="Control Flow Graph", help="Graph title")
    parser.add_argument("--sample-edges", action="store_true", help="Sample edges for large graphs")
    parser.add_argument("--no-cycles", action="store_true", help="Disable cycle detection")
    args = parser.parse_args()
    
    # Apply settings
    FibonacciStyle.SAMPLE_EDGES = args.sample_edges
    FibonacciStyle.HIGHLIGHT_CYCLES = not args.no_cycles
    
    print("🔍 Loading graph data...")
    with open(args.json, 'r') as f:
        semo = json.load(f)
    G = build_graph(semo)
    
    os.makedirs("figures", exist_ok=True)
    output = f"figures/{args.name}.{args.format}"
    
    print(f"📊 Graph has {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
    print(f"📍 Entry node: {G.graph['entry']}")
    print("🚀 Rendering optimized graph (this may take a moment)...")
    
    fig = render_optimized_cfg(G, args.title)
    
    print("💾 Saving figure...")
    plt.savefig(output, format=args.format, dpi=300, bbox_inches="tight",
               facecolor=FibonacciStyle.BG_COLOR, pad_inches=0.3)
    plt.close(fig)
    
    print(f"✅ SAVED: {output}")

if __name__ == "__main__":
    main()

## View Semo Graph
# python read_semo_graph.py --json opcodes/orion_semograph.json --name orion_semograph --format png --sample-edges --no-cycles