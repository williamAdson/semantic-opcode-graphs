import os
import csv
import json
import zlib
import base64
import argparse
from tqdm import tqdm

import sys
csv.field_size_limit(sys.maxsize)

# =========================
# CONFIG
# =========================
CHUNK_SIZE = 1000

TERMINALS = {"STOP", "RETURN", "REVERT", "INVALID"}
JUMPS = {"JUMP", "JUMPI"}

GLOBAL_OPCODE_VOCAB = {
    "STOP": 0, "ADD": 1, "MUL": 2, "SUB": 3,
    "DIV": 4, "SDIV": 5, "MOD": 6, "SMOD": 7,
    "JUMP": 8, "JUMPI": 9, "JUMPDEST": 10,
    "CALL": 11, "DELEGATECALL": 12, "STATICCALL": 13,
    "SLOAD": 14, "SSTORE": 15,
    "RETURN": 16, "REVERT": 17,
}

# =========================
# PARSER
# =========================
def parse_opcode_sequence(opcode_str):
    if not isinstance(opcode_str, str) or not opcode_str.strip():
        return []
    return [{"address": i, "opcode": op} for i, op in enumerate(opcode_str.split())]


# =========================
# CFG BUILDER (IMPROVED)
# =========================
def build_cfg(opcode_str):

    ops = parse_opcode_sequence(opcode_str)
    if not ops:
        return None

    enriched = []
    for op in ops:
        opcode = op["opcode"]

        enriched.append({
            "pc": op["address"],
            "opcode": opcode,
            "is_jump": opcode in JUMPS,
            "is_terminal": opcode in TERMINALS,
            "is_conditional": opcode == "JUMPI",
            "is_call": opcode in {"CALL", "DELEGATECALL", "STATICCALL"},
            "is_storage": opcode in {"SLOAD", "SSTORE"},
        })

    # ------------------------
    # Nodes
    # ------------------------
    nodes = []
    for i, op in enumerate(enriched):
        nodes.append({
            "id": i,
            "pc": op["pc"],
            "opcode": op["opcode"],
            "features": {
                "is_call": int(op["is_call"]),
                "is_storage": int(op["is_storage"]),
                "is_jump": int(op["is_jump"]),
                "is_terminal": int(op["is_terminal"]),
            }
        })

    # ------------------------
    # Sequential edges
    # ------------------------
    edges = []
    for i in range(len(nodes) - 1):
        edges.append((i, i + 1, "SEQUENTIAL"))

    # ------------------------
    # STATIC JUMP RESOLUTION
    # ------------------------
    jump_targets = {}
    for i in range(len(enriched) - 1):
        if enriched[i]["opcode"].startswith("PUSH") and enriched[i+1]["opcode"] == "JUMP":
            jump_targets[i+1] = enriched[i]["pc"]

    # ------------------------
    # Blocks
    # ------------------------
    blocks = []
    current = []
    bid = 0

    for i, op in enumerate(enriched):
        current.append(i)

        if op["is_jump"] or op["is_terminal"] or i == len(enriched) - 1:
            blocks.append({"id": bid, "ops": current[:]})
            current = []
            bid += 1

    # ------------------------
    # Control Flow
    # ------------------------
    for i, block in enumerate(blocks):

        last = block["ops"][-1]
        op = enriched[last]

        # FALLTHROUGH
        if not op["is_terminal"] and op["opcode"] != "JUMP":
            if i + 1 < len(blocks):
                edges.append((last, blocks[i+1]["ops"][0], "FALLTHROUGH"))

        # STATIC JUMP
        if last in jump_targets:
            target_pc = jump_targets[last]
            for j, o in enumerate(enriched):
                if o["pc"] == target_pc:
                    edges.append((last, j, "JUMP_STATIC"))

        # DYNAMIC fallback
        elif op["opcode"] == "JUMP":
            for j, o in enumerate(enriched):
                if o["opcode"] == "JUMPDEST":
                    edges.append((last, j, "JUMP_DYNAMIC"))

        # JUMPI
        if op["opcode"] == "JUMPI":
            for j, o in enumerate(enriched):
                if o["opcode"] == "JUMPDEST":
                    edges.append((last, j, "JUMPI_TRUE"))

            if i + 1 < len(blocks):
                edges.append((last, blocks[i+1]["ops"][0], "JUMPI_FALSE"))

    # ------------------------
    # DATA DEPENDENCY (NEW)
    # ------------------------
    last_storage = None
    last_call = None

    for i, op in enumerate(enriched):

        if op["is_call"]:
            last_call = i

        if op["is_storage"]:
            if last_storage is not None:
                edges.append((last_storage, i, "DATA_DEP"))

            if last_call is not None:
                edges.append((last_call, i, "CALL_EFFECT"))

            last_storage = i

    # ------------------------
    # SEQUENCE (FIXED)
    # ------------------------
    sequence = [
        GLOBAL_OPCODE_VOCAB.get(op["opcode"], 0)
        for op in enriched
    ]

    return {
        "nodes": nodes,
        "edges": edges,
        "blocks": blocks,
        "sequence": sequence
    }


# =========================
# COMPRESSION
# =========================
def compress_json(data):
    return base64.b64encode(
        zlib.compress(json.dumps(data).encode())
    ).decode()


# =========================
# STREAM PROCESSOR
# =========================
def process_csv(input_csv, output_csv):

    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    with open(input_csv, "r", encoding="utf-8") as fin, \
         open(output_csv, "w", newline="", encoding="utf-8") as fout:

        reader = csv.DictReader(fin)
        fieldnames = reader.fieldnames + ["semoCFG"]

        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()

        for i, row in enumerate(tqdm(reader)):

            opcode_str = row.get("opcode", "")
            cfg = build_cfg(opcode_str)

            if cfg is None:
                continue

            try:
                row["semoCFG"] = compress_json(cfg)
                writer.writerow(row)

            except Exception as e:
                print(f"[Skip row {i}] {e}")


# =========================
# MAIN
# =========================
if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--out", required=True)

    args = parser.parse_args()

    print(f"[Processing] {args.csv}")
    process_csv(args.csv, args.out)
    print(f"[Saved] {args.out}")

## Generate Semantic Opcode Graphs
# python semoCFG.py \
#   --csv ../dataset/raw_dataset.csv \
#   --out ../dataset/semantic_dataset.csv
## Use Semantic Opcode Graphs
# import zlib, base64, json
# def decompress_cfg(s):
#     return json.loads(zlib.decompress(base64.b64decode(s)))