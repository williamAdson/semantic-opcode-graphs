# SemoCFGs

## Description

Semantic Opcode Control Flow Graphs **(SemoCFGs)** are semantically enhanced graph representations of control flow and computation derived from opcode sequence execution in Ethereum Virtual Machine (EVM).

Unlike traditional Control Flow Graphs (CFGs) that only model execution flow, SemoCFGs integrate:

- Opcode-level semantic information
- Control-flow relationships
- Data dependencies
- Call effects
- Basic block structure
- Sequential opcode representations

---
![plot](./library/figures/owasp_semograph.png)

## Structure

SemoCFG presents an execution semantic representation of opcodes as CFGs. This structure is shown below:

```json
{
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

The components of **SemoCFGs** captures the execution order, state interactions, control flow divergence, external interactions and dependency propagation of the target smart contract.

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
- structural execution analysis

---

### 4. Opcode Sequence

The `sequence` field contains opcode IDs encoded as integers.

```json
"sequence": [0, 0, 8, 9, 14, 15]
```
---

### 5. Meta Information

The `meta` field stores additional control flow details.

```json
"meta": {
  "num_nodes": 6,
  "num_edges": 12,
  "num_blocks": 2
}
```

---

## Motivation

SemoCFGs are designed to address the following limitations of EVM opcodes, ASTs and CFG representations.

### 1. EVM Opcodes
Limitations:
- weak semantic modeling
- poor structural execution context
- poor control-flow representation

### 2. CFG or AST Representations
Limitations:
- ambiguous data-flow semantics
- weak opcode-level modeling
- insufficient external call reasoning

---

## Usage

**SemoCFGs** can be created and used by following the guides below:

### 1. Script

Install
```text
cd library
```

Use
```python
from semoCFG import build_cfg

graph = build_cfg(bytecode)

print(graph["nodes"])
print(graph["edges"])
```

### 2. CLI

Convert bytecode to opcode
Use
```text
python disassemble_evm_opcode.py ../projects/orion.evm -o orion.txt
```

Create SemoCFG from opcode
Use
```text
python create_semo_graph.py --txt opcodes/orion.txt --output opcodes/orion_semograph.json --f json
```

Read SemoCFG 
Use
```text
python read_semo_graph.py --json opcodes/orion_semograph.json --name orion_semograph --format png --sample-edges --no-cycles
```

Analyze SemoCFG
Use
```text
python analyze_semo_graph.py --json opcodes/orion_semograph.json
```

**NOTE:** The conversion of bytecode to opcode sequences is done through a disassembler.

---

## Limitations

Although SemoCFGs improve semantic representation they are a few limitations that remain.

### 1. Dynamic EVM Behavior

Some runtime behaviors cannot be fully recovered statically:
- dynamic jump resolution, runtime storage interactions and delegate call context.

### 2. Data Dependency Approximation
`DATA_DEP`: 
- edges are statically inferred and may not capture all runtime dependencies.

---

## Compatibility

SemoCFGs were designed alongside datasets such as:

- EVM vulnerability datasets [SmartMalDB](https://huggingface.co/datasets/Adson59/smartmaldb)
- EVM vulnerability corpora

---

## Citations

If you use SemoCFGs in your research, please cite:

```bibtex
@misc{semoCFG,
  author = {B. William},
  title = {SemoCFGs},
  publisher = {Github},
  url= {https://github.com/williamAdson/semantic-opcode-graphs},
}
```
