# Sementatic Opcode Control Flow Graphs (SemoCFGs)

## Description

**SemoCFGs (Semantic Opcode Control Flow Graphs)** are semantically enhanced graph representations of control flow and computation derived from opcode sequence execution in Ethereum Virtual Machine (EVM) based smart contracts.

Unlike traditional Control Flow Graphs (CFGs) that only model execution flow, SemoCFGs integrate:

- Opcode-level semantic information
- Control-flow relationships
- Data dependencies
- Call effects
- Basic block structure
- Sequential opcode representations

This representation is specifically designed for deep learning architectures such as:

- EVM Opcode Graph Analasis
- EVM Opcode Visualizations
- Graph Attention Networks (GATs)
- Graph Neural Networts (GNNs)

SemoCFGs are generated from EVM opcode sequences and preserve both syntactic and semantic execution behavior.

---

## Structure

```json
semoCFG = {
  "nodes": [
    {
      "id": 0,
      "pc": 0,
      "opcode": "PUSH1",
      "features": {
        "is_call": 0,
        "is_storage": 0,
        "is_jump": 0,
        "is_terminal": 0
      }
    }
  ],

  "edges": [
    [0, 1, "SEQUENTIAL"],
    [1, 5, "JUMP_STATIC"],
    [2, 6, "JUMPI_TRUE"],
    [2, 3, "JUMPI_FALSE"],
    [4, 7, "DATA_DEP"],
    [3, 8, "CALL_EFFECT"]
  ],

  "blocks": [
    {
      "id": 0,
      "ops": [0, 1, 2]
    },
    {
      "id": 1,
      "ops": [3, 4]
    }
  ],

  "sequence": [0, 0, 8, 9, 14, 15],

  "meta": {
    "num_nodes": 6,
    "num_edges": 12,
    "num_blocks": 2
  }
}
```

---

## Components

### 1. Nodes

Each node represents a single EVM opcode instruction.

#### Node Fields

| Field | Description |
|---|---|
| `id` | Unique node identifier |
| `pc` | Program counter |
| `opcode` | EVM opcode |
| `features` | Semantic opcode attributes |

#### Semantic Features

| Feature | Description |
|---|---|
| `is_call` | Indicates external/internal call operations |
| `is_storage` | Indicates storage access operations |
| `is_jump` | Indicates control-flow altering operations |
| `is_terminal` | Indicates terminating instructions |

---

### 2. Edges

Edges model execution semantics and inter-instruction relationships.

#### Supported Edge Types

| Edge Type | Description |
|---|---|
| `SEQUENTIAL` | Sequential opcode execution |
| `JUMP_STATIC` | Static jump target |
| `JUMP_DYNAMIC` | Dynamic jump target |
| `JUMPI_TRUE` | Conditional jump taken branch |
| `JUMPI_FALSE` | Conditional jump fall-through branch |
| `DATA_DEP` | Data dependency relationship |
| `CALL_EFFECT` | External call effect dependency |

#### Example

```text
SLOAD → CALL → SSTORE
```

The above execution chain can be linked using:
- `SEQUENTIAL`
- `DATA_DEP`
- `CALL_EFFECT`

This is particularly important for modeling:
- reentrancy vulnerabilities
- state dependency propagation
- external interaction effects

---

### 3. Basic Blocks

The `blocks` field groups opcode nodes into basic blocks.

```json
{
  "id": 0,
  "ops": [0, 1, 2]
}
```

This enables:
- hierarchical graph learning
- block-level pooling
- structural execution analysis

---

### 4. Opcode Sequence

The `sequence` field contains opcode IDs encoded as integers.

```json
"sequence": [0, 0, 8, 9, 14, 15]
```

This representation is designed for:
- Transformer encoders
- sequence modeling

---

### 5. Meta Information

The `meta` field stores additional graph-level details.

```json
"meta": {
  "num_nodes": 6,
  "num_edges": 12,
  "num_blocks": 2
}
```

Additional graph details can also be included depending on implementation.

---

## Design

SemoCFGs are designed to support graph models combining:
- graph learning
- semantic reasoning
- sequence modeling

---

SemoCFGs were designed to address the following limitations of pure or disassembled opcodes and direct CFG representations.

### Pure/Disassembled Opcode Sequences

#### Pure EVM Opcodes
Limitations:
- weak semantic modeling

#### Disassembled EVM Opcodes
Limitations:
- poor structural execution context
- poor control-flow representation

#### Direct CFG Representations
Limitations:
- ambiguous data-flow semantics
- weak opcode-level modeling
- insufficient external call reasoning

## Advantages

| Capability | Supported |
|---|---|
| Opcode semantics | ✓ |
| Control flow | ✓ |
| Data dependencies | ✓ |
| External call effects | ✓ |
| Basic block hierarchy | ✓ |
| Sequence learning | ✓ |
| Graph learning | ✓ |
| Open-set modeling | ✓ |

---

## Usage

### Workflow

1. Install
Use
```linux
pip install -r requirements.txt
```

2. Create SemoCFG
Use
```python
from semoCFG import build_semocfg

graph = build_cfg(bytecode)

print(graph["nodes"])
print(graph["edges"])
```

### Input

SemoCFGs are generated from:
- EVM bytecode
- disassembled opcode streams
- smart contract binaries

1. Convert bytecode to disassembled opcode
Use
```linux
python disassemble_evm_opcode.py ../projects/orion.evm -o orion.txt
```

2. Create semantic graph of the opcode
Use
```linux
python create_semo_graph.py --txt opcodes/orion.txt --output opcodes/orion_semograph.json --f json
```

3. Read semantic opcode graph 
Use
```linux
python read_semo_graph.py --json opcode/orion_semograph.json --name orion_semograph --format png --sample-edges --no-cycles
```

4. Analyze semantic opcode graph
Use
```linux
python analyze_semo_graph.py --json opcodes/orion_semograph.json
```

---
### Limitations

Although SemoCFGs improve semantic representation, several limitations remain.

#### 1. Dynamic EVM Behavior

Some runtime behaviors cannot be fully recovered statically:
- dynamic jump resolution
- runtime storage interactions
- delegate call context

#### 2. Data Dependency Approximation

`DATA_DEP` edges are statically inferred and may not capture all runtime dependencies.


#### 3. Scalability

Large contracts may generate:
- dense graphs
- large edge counts
- expensive graph attention computations


---

## Compatibility

SemoCFGs were designed alongside datasets such as:

- SmartMalDB
- opcode-level Ethereum datasets
- EVM vulnerability corpora

---

## Citations

If you use SemoCFGs in your research, please cite:

```bibtex
@misc{smartmaldb25,
  author = {B. William},
  title = {SemoCFGs},
  publisher = {Github},
  url= {https://github.com/williamAdson/semantic-opcode-graphs},
}
```