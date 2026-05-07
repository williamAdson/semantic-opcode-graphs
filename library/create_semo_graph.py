# In any Python file
import argparse
import json
import csv
from pathlib import Path
from typing import Dict, Any
import sys
try:
    from semoCFG import build_cfg, compress_json 
except ImportError:
    print("❌ Install: pip install -e . or adjust import")
    sys.exit(1)

def process_single_txt(txt_file: str, output_file: str, format_type: str = "json") -> Dict[str, Any]:
    """Process single TXT opcode file → semoGraph"""
    
    # Read opcode sequence
    with open(txt_file, "r", encoding="utf-8") as f:
        opcode_str = f.read().strip()
    
    print(f"📖 Loaded: {txt_file} ({len(opcode_str.split())} opcodes)")
    
    # Build semoCFG (your function)
    cfg = build_cfg(opcode_str)
    if not cfg:
        print("❌ Failed to build CFG")
        return {}
    
    # Ensure output folder (opcodes/)
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    # Save based on format
    if format_type == "json":
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    
    elif format_type == "csv":
        csv_file = Path(output_file)
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "semoCFG"])
            writer.writerow([Path(txt_file).stem, compress_json(cfg)])
    
    elif format_type == "compressed":
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(compress_json(cfg))
    
    else:
        raise ValueError("Format must be 'json', 'csv', or 'compressed'")
    
    print(f"✅ Saved: {output_file}")
    print(f"📊 Stats: {cfg.get('stats', {})}")
    return cfg

def main():
    parser = argparse.ArgumentParser(description="semoCFG Processor")
    parser.add_argument("--txt", "-t", required=True, help="Input opcode TXT file")
    parser.add_argument("--output", "-o", help="Output file (default: opcodes/*.json)")
    parser.add_argument("--format", "-f", choices=["json", "csv", "compressed"], 
                       default="json", help="Output format")
    parser.add_argument("--batch", nargs="*", help="Batch process multiple TXT files")
    
    args = parser.parse_args()
    
    if args.batch:
        for txt_file in args.batch:
            output = args.output or f"opcodes/{Path(txt_file).stem}.json"
            process_single_txt(txt_file, output, args.format)
        return
    
    # Auto-generate output path in opcodes/
    if not args.output:
        args.output = f"opcodes/{Path(args.txt).stem}_semograph.json"
    
    # Process single file
    process_single_txt(args.txt, args.output, args.format)

if __name__ == "__main__":
    main()

## Generate Graph
# python create_semo_graph.py --txt opcodes/orion.txt --output opcodes/orion_semograph.json --f json

## Verify Graph
# cat opcodes/orion_semograph.json | jq '.stats'