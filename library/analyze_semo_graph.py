import pandas as pd
import json
import zlib
import base64
import argparse
from pathlib import Path
from collections import Counter
from typing import Dict, List, Any

# =========================
# CONFIG (CLI-driven)
# =========================

# =========================
# DECOMPRESS (Enhanced)
# =========================
def try_decompress(s: str) -> Dict[str, Any]:
    """Try multiple decompression methods"""
    if pd.isna(s) or s == "":
        return {}
    
    try:
        # Method 1: base64 + zlib (your semoCFG format)
        return json.loads(zlib.decompress(base64.b64decode(s)).decode())
    except:
        try:
            # Method 2: plain JSON
            return json.loads(s)
        except:
            # Method 3: compressed string only
            try:
                return json.loads(base64.b64decode(s).decode())
            except:
                print(f"⚠️  Failed to decompress: {s[:50]}...")
                return {}

# =========================
# INSPECT SINGLE SAMPLE
# =========================
def inspect_one(data_source: Dict[str, Any], idx: int = 0, source_type: str = "csv"):
    """Inspect single semoCFG"""
    print(f"\n🔍 Inspecting sample {idx} ({source_type.upper()})")

    if source_type == "csv":
        cfg = try_decompress(data_source.iloc[idx][data_source.columns[0]])
    else:  # json
        with open(data_source, "r") as f:
            cfg = json.load(f)

    if not cfg:
        print("❌ Empty/Invalid CFG")
        return

    print("\n--- BASIC INFO ---")
    print(f"Nodes:     {len(cfg.get('nodes', [])):,}")
    print(f"Edges:     {len(cfg.get('edges', [])):,}")
    print(f"Blocks:    {len(cfg.get('blocks', [])):,}")
    print(f"Sequence:  {len(cfg.get('sequence', [])):,}")

    print("\n--- NODE SAMPLE (first 3) ---")
    for node in cfg.get("nodes", [])[:3]:
        print(f"  {node}")

    print("\n--- EDGE SAMPLE (first 5) ---")
    for edge in cfg.get("edges", [])[:5]:
        print(f"  {edge}")

    print("\n--- BLOCK SAMPLE (first 2) ---")
    for block in cfg.get("blocks", [])[:2]:
        print(f"  {block}")

    print("\n--- SEQUENCE SAMPLE (first 10) ---")
    print(f"  {cfg.get('sequence', [])[:10]}")

# =========================
# GLOBAL ANALYSIS
# =========================
def dataset_stats(df: pd.DataFrame, column: str):
    """Analyze entire dataset"""
    print("\n📊 DATASET ANALYSIS")

    total = len(df)
    valid_cfgs = 0
    empty_blocks = 0
    empty_seq = 0

    edge_types = Counter()
    node_counts = []
    edge_counts = []

    cfg_column = df[column]

    for i in tqdm(range(total), desc="Analyzing"):
        cfg = try_decompress(cfg_column.iloc[i])

        if cfg:
            valid_cfgs += 1
            nodes = len(cfg.get("nodes", []))
            edges = len(cfg.get("edges", []))
            
            node_counts.append(nodes)
            edge_counts.append(edges)

            # Edge type stats
            for _, _, etype in cfg.get("edges", []):
                edge_types[etype] += 1

            if not cfg.get("blocks"):
                empty_blocks += 1
            if not cfg.get("sequence"):
                empty_seq += 1

    print(f"\n--- SUMMARY ---")
    print(f"Total samples:     {total:,}")
    print(f"Valid semoCFGs:    {valid_cfgs:,} ({valid_cfgs/total*100:.1f}%)")
    print(f"Empty blocks:      {empty_blocks:,}")
    print(f"Empty sequences:   {empty_seq:,}")

    if node_counts:
        print(f"\n--- GRAPH SIZES ---")
        print(f"Avg nodes:     {sum(node_counts)/len(node_counts):.1f}")
        print(f"Median nodes:  {sorted(node_counts)[len(node_counts)//2]:,}")
        print(f"Max nodes:     {max(node_counts):,}")
        print(f"Avg edges:     {sum(edge_counts)/len(edge_counts):.1f}")

    print(f"\n--- EDGE TYPES ---")
    for etype, count in edge_types.most_common(10):
        print(f"  {etype:12s}: {count:,}")

# =========================
# VALIDATION
# =========================
def validate_dataset(df: pd.DataFrame, column: str):
    """Validate CFG structure"""
    print("\n🔍 VALIDATION CHECKS")
    
    errors = Counter()
    total = len(df)
    
    for i in tqdm(range(total), desc="Validating"):
        cfg = try_decompress(df[column].iloc[i])
        
        if not cfg:
            errors["empty_cfg"] += 1
            continue
        
        # Required fields
        if "nodes" not in cfg:
            errors["missing_nodes"] += 1
        if "edges" not in cfg:
            errors["missing_edges"] += 1
        if "sequence" not in cfg:
            errors["missing_sequence"] += 1
        
        # Length consistency
        if len(cfg.get("nodes", [])) != len(cfg.get("sequence", [])):
            errors["seq_mismatch"] += 1
    
    print("\n--- VALIDATION RESULTS ---")
    for error, count in errors.items():
        print(f"  ❌ {error}: {count:,} ({count/total*100:.1f}%)")

# =========================
# MAIN CLI
# =========================
def main():
    parser = argparse.ArgumentParser(description="Analyze semoCFG Dataset")
    parser.add_argument("--csv", help="CSV file with semoCFG column")
    parser.add_argument("--json", help="Single JSON semoGraph file")
    parser.add_argument("--column", default="semoCFG", help="CSV column name")
    parser.add_argument("--idx", type=int, default=0, help="Sample index to inspect")
    
    args = parser.parse_args()
    
    if not args.csv and not args.json:
        print("❌ Specify --csv or --json")
        parser.print_help()
        return
    
    if args.csv:
        print(f"📁 Loading CSV: {args.csv}")
        df = pd.read_csv(args.csv)
        print(f"📊 Dataset: {len(df):,} rows")
        
        inspect_one(df, args.idx, args.column)
        dataset_stats(df, args.column)
        validate_dataset(df, args.column)
    
    if args.json:
        print(f"📁 Loading JSON: {args.json}")
        inspect_one(args.json, 0, "json")

if __name__ == "__main__":
    main()

## Analyze SemoCFGs
# python analyze_semo_graph.py --csv ../dataset/semantic_dataset.csv
# python analyze_semo_graph.py --csv dataset.csv --idx 5 --column semoCFG
# python analyze_semo_graph.py --json opcodes/orion_semograph.json
# python analyze_semo_graph.py --csv mydata.csv --column graph_data