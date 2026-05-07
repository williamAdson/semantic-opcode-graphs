#!/usr/bin/env python3
"""
EVM Disassembler - Pass .evm file as argument, save to opcodes/ folder
Usage: python disassemble.py path/to/your.evm
"""

import os
import sys
import argparse
import pandas as pd
import binascii
from pyevmasm import disassemble_all
from tqdm import tqdm
from pathlib import Path

tqdm.pandas()

def normalize_bytecode(bytecode):
    if not isinstance(bytecode, str):
        return bytecode

    if bytecode.startswith("0x"):
        bytecode = bytecode[2:]

    bytecode = bytecode.strip().lower()
    if len(bytecode) % 2 != 0:
        return None

    try:
        return binascii.unhexlify(bytecode)
    except:
        return None


def safe_disassemble(bytecode):
    raw = normalize_bytecode(bytecode)
    if raw is None:
        return None

    try:
        return " ".join([ins.name for ins in disassemble_all(raw)])
    except Exception:
        return None


def read_evm_file(filename):
    """Read .evm file as bytes"""
    try:
        with open(filename, "rb") as f:
            bytecode = f.read()
        print(f"✅ Loaded {filename}: {len(bytecode)} bytes")
        return bytecode
    except FileNotFoundError:
        print(f"❌ File not found: {filename}")
        return None
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None

def ensure_opcodes_folder():
    """Create opcodes/ folder if it doesn't exist"""
    opcodes_dir = Path("opcodes")
    opcodes_dir.mkdir(exist_ok=True)
    print(f"📁 Output folder: {opcodes_dir.absolute()}")

def analyze_disassembly(disassembled, filename):
    """Analyze the disassembled opcodes"""
    if not disassembled:
        return
    
    opcodes = disassembled.split()
    print(f"\n📊 {Path(filename).stem} Analysis:")
    print(f"   Total instructions: {len(opcodes):,}")
    print(f"   Unique opcodes: {len(set(opcodes))}")
    
    # Most common opcodes
    from collections import Counter
    common = Counter(opcodes).most_common(10)
    print("   Top 10 opcodes:")
    for opcode, count in common:
        print(f"     {opcode}: {count:,} ({count/len(opcodes)*100:.1f}%)")

def main():
    parser = argparse.ArgumentParser(description="Disassemble EVM bytecode")
    parser.add_argument("input_file", help="Path to .evm file")
    parser.add_argument("--output", "-o", help="Output filename (default: same as input)")
    
    args = parser.parse_args()
    
    # Validate input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"❌ Input file not found: {input_path}")
        sys.exit(1)
    
    if not input_path.suffix.lower() == '.evm':
        print(f"⚠️  Warning: File doesn't have .evm extension")
    
    # Create opcodes folder
    ensure_opcodes_folder()
    
    # Read file
    bytecode = read_evm_file(input_path)
    if not bytecode:
        sys.exit(1)
    
    # Disassemble
    print("🔄 Disassembling...")
    disassembled = safe_disassemble(bytecode)
    
    if not disassembled:
        print("❌ Disassembly failed")
        sys.exit(1)
    
    # Determine output filename
    if args.output:
        output_filename = args.output
    else:
        # Use input filename without extension + .txt
        output_filename = input_path.stem + "_opcodes.txt"
    
    output_path = Path("opcodes") / output_filename
    
    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(disassembled)
    
    # Analysis
    analyze_disassembly(disassembled, input_path)
    
    print(f"\n✅ SUCCESS!")
    print(f"💾 Saved: {output_path.absolute()}")
    print(f"📄 Size: {len(disassembled):,} characters")

if __name__ == "__main__":
    main()

## Disassemble Opcodes
# python disassemble_evm_opcode.py ../projects/orion.evm -o orion.txt