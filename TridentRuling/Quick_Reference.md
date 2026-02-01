# TridentNode Enhanced - Quick Reference Guide

## Installation & Setup

```python
# No installation needed - pure Python 3.8+
# Optional: pip install sympy --break-system-packages

from trident_enhanced import TridentNode
```

## 30-Second Quick Start

```python
# Initialize
trident = TridentNode(bucket_count=8)

# Add expressions
trident.insert_symbolic("base = 1000", 0)
trident.insert_symbolic("total = base * 2 + 500", 1)

# Link buckets
trident.link_buckets(0, 1, "feeds")

# Resolve
result = trident.resolve(0, {'base': 1000})
print(result)
```

## Common Patterns

### Pattern 1: Simple Calculation

```python
trident = TridentNode()
trident.insert_symbolic("result = 10 + 5 * 2", 0)
result = trident.resolve(0)
# Output: result = 20
```

### Pattern 2: Variable Substitution

```python
trident = TridentNode()
trident.insert_symbolic("total = price * quantity", 0)
result = trident.resolve(0, {'price': 25, 'quantity': 4})
# Output: total = 100
```

### Pattern 3: Multi-Bucket Chain

```python
trident = TridentNode()
trident.insert_symbolic("step1 = base", 0)
trident.insert_symbolic("step2 = step1 * 2", 1)
trident.insert_symbolic("step3 = step2 + 100", 2)

trident.link_buckets(0, 1, "feeds")
trident.link_buckets(1, 2, "feeds")

result = trident.resolve(0, {'base': 50})
# Chain: step1=50 → step2=100 → step3=200
```

### Pattern 4: Statutory Processing (MHA s.117)

```python
trident = TridentNode("MHA_1983")
trident.insert_symbolic("s.117_after_care_eligible = True", 0)
trident.insert_symbolic("recovery = 10000 + 2500 * months", 1)
trident.link_buckets(0, 1, "enables")

result = trident.resolve(0, {'months': 4})
# Triggers statutory rules + computes recovery: £20,000
```

## Expression Syntax

### Operators (in precedence order)

| Operator | Description | Example |
|----------|-------------|---------|
| `()` | Parentheses | `(2 + 3) * 4` |
| `^`, `**` | Exponentiation | `2 ^ 3` or `2 ** 3` |
| `*`, `/` | Multiply, Divide | `10 * 5`, `20 / 4` |
| `+`, `-` | Add, Subtract | `10 + 5`, `20 - 5` |

### Supported Types

- **Numbers**: `10`, `3.14`, `0.5`
- **Identifiers**: `x`, `total`, `s.117_eligible`
- **Booleans**: `True`, `False`
- **Assignments**: `variable = expression`

### Examples

```python
"x = 10"                          # Simple assignment
"result = 2 + 3 * 4"             # Precedence: result = 14
"calc = (2 + 3) * 4"             # Parentheses: calc = 20
"total = base * rate + fee"      # Multiple vars
"s.117_eligible = True"          # Dot identifiers
"amount = 1000 + 250 * months"   # Mixed
```

## API Cheat Sheet

### TridentNode

```python
# Initialize
trident = TridentNode(data="optional_id", bucket_count=8)

# Insert expression
trident.insert_symbolic(expression: str, bucket_idx: int = 0)

# Link buckets
trident.link_buckets(from_idx: int, to_idx: int, relation: str = "depends")

# Resolve
result = trident.resolve(bucket_idx: int = 0, context_variables: dict = None)

# Traverse graph
chain = trident.traverse_graph(start_idx: int = 0)

# Export
json_str = trident.to_json()
markdown = trident.export_markdown()

# Check conflicts
conflicts = trident.get_conflicts()
```

### Resolution Result Structure

```python
{
    'status': 'resolved',           # Status string
    'bucket': 0,                    # Starting bucket
    'authority': 'Channel_2_...',  # Resolving authority
    'timestamp': '2026-02-01...',  # ISO timestamp
    'computed_values': {            # Evaluated expressions
        'expression_name': {
            'value': 123,           # Numeric result
            'symbolic': 'x + y'     # Symbolic form
        }
    },
    'statutory_outcomes': [         # Applied rules
        {
            'status': '...',
            'rule_name': '...',
            'section': '...'
        }
    ],
    'chain_length': 2               # Resolution path length
}
```

## Bucket System

### Gosilang Phonetic Mapping

| Bucket | Phonetic | Common Use |
|--------|----------|------------|
| 0 | G | Graph/Starting point |
| 1 | O | Output/Results |
| 2 | S | State/Status |
| 3 | I | Input/Intermediate |
| 4 | L | Logic/Computation |
| 5 | A | Auxiliary/Helper |
| 6 | N | Normative/Rules |
| 7 | G | General/Misc |

### Bucket Operations

```python
# Access bucket
bucket = trident.buckets[0]

# Check if bucket has content
has_content = bucket['content'] is not None

# Get bucket metadata
phonetic = bucket['metadata']['phonetic_hash']
reference = bucket['metadata']['statutory_ref']
```

## Graph Operations

### Relationship Types

- `"depends"` - Dependency relationship
- `"enables"` - Enabling relationship
- `"feeds"` - Data flow relationship
- `"triggers"` - Event trigger relationship
- Custom strings allowed

### Graph Patterns

```python
# Linear chain: A → B → C
trident.link_buckets(0, 1, "feeds")
trident.link_buckets(1, 2, "feeds")

# Fan-out: A → B, A → C
trident.link_buckets(0, 1, "enables")
trident.link_buckets(0, 2, "enables")

# Convergence: A → C, B → C
trident.link_buckets(0, 2, "feeds")
trident.link_buckets(1, 2, "feeds")
```

## Statutory Rules

### Built-in Rules

#### Mental Health Act 1983 s.117
```python
Triggers when:
  - s117_eligible = True
  - section_type in ['3', '37', '47', '48']

Provides:
  - status: 'discharge_eligible'
  - aftercare_required: True
  - deadline: (current_date + 28 days)
  - authority: 'Local Social Services Authority'
```

#### Financial Recovery
```python
Triggers when:
  - recovery_eligible = True
  - months_delayed: numeric

Provides:
  - base_amount: £10,000
  - monthly_penalty: £2,500
  - total_recovery: £10,000 + (£2,500 × months)
```

### Adding Custom Rules

```python
from trident_enhanced import StatutoryRule

rule = StatutoryRule(
    name="my_rule",
    section="Section 123",
    conditions={
        'eligible': True,
        'amount': lambda x: x > 1000
    },
    outcomes={
        'status': 'approved',
        'fee': lambda ctx: ctx['amount'] * 0.1
    }
)

trident.statutory_engine.add_rule(rule)
```

## Debugging

### Enable Logging

```python
# Check internal log
for entry in trident.log:
    print(f"{entry['timestamp']}: {entry['message']}")
```

### Check Channel State

```python
for i, channel in enumerate(trident.channels):
    print(f"Channel {i}: {channel.role.name}")
    print(f"  Slotted: {channel.slotted}")
    print(f"  Buffer size: {len(channel.buffer)}")
```

### Detect Conflicts

```python
conflicts = trident.get_conflicts()
if conflicts:
    for channel_id, conflict_list in conflicts.items():
        print(f"Channel {channel_id} has {len(conflict_list)} conflicts")
```

### Export for Analysis

```python
# JSON for programmatic analysis
with open('state.json', 'w') as f:
    f.write(trident.to_json())

# Markdown for human review
with open('report.md', 'w') as f:
    f.write(trident.export_markdown())
```

## Performance Tips

1. **Reuse TridentNode instances** - initialization is relatively expensive
2. **Batch insertions** - insert all expressions before linking
3. **Use symbolic evaluation** - install sympy for better performance
4. **Limit chain depth** - keep chains under 10 buckets for optimal speed
5. **Cache resolutions** - store resolution results if re-running same context

## Common Errors

### IndexError: Bucket index out of range
```python
# Wrong: bucket_idx >= bucket_count
trident.insert_symbolic("x = 1", 10)  # Only 8 buckets (0-7)

# Correct:
trident.insert_symbolic("x = 1", 0)
```

### ValueError: Expected '='
```python
# Wrong: Missing assignment operator
sym = SymbolicExpression("10 + 20")  # No variable assignment

# Correct:
sym = SymbolicExpression("result = 10 + 20")
```

### KeyError in variable substitution
```python
# Wrong: Variable not in context
result = trident.resolve(0, {'x': 10})  # But expression uses 'y'

# Correct: Provide all variables
result = trident.resolve(0, {'x': 10, 'y': 20})
```

## Testing

### Run Test Suite

```bash
python3 test_suite.py
```

### Quick Validation

```python
# Verify installation
from trident_enhanced import TridentNode
trident = TridentNode()
print(f"✓ TridentNode v2.0 - {len(trident.buckets)} buckets ready")
```

## Examples Repository

See `/mnt/user-data/outputs/` for:
- `trident_enhanced.py` - Full implementation
- `test_suite.py` - Comprehensive tests (40 test cases)
- `TridentNode_Documentation.md` - Complete documentation
- `TridentNode_Interactive.html` - Interactive guide

## Getting Help

1. Check the comprehensive documentation
2. Review test cases for usage patterns
3. Examine the interactive HTML guide
4. Inspect source code docstrings

---

**TridentNode Enhanced v2.0** | February 2026 | MIT License
