# TridentNodeRuling – Symbolic Expression & Statutory Resolution Prototype

**Gosilang Trident Symbolic Expression and Intent Module (GSI)**  
A tripolar (three-channel) dynamic data structure experiment for symbolic parsing, statutory interpretation, and rule-based resolution — originally inspired by conceptual notes on symbolic intent modeling and Mental Health Act s.117 after-care logic.

## What was achieved in this prototype

This is a working proof-of-concept that demonstrates the core ideas from the Gosilang / Trident architecture conversations:

- **Tripolar channel architecture** (Channel 0: Input / lexical ingestion, Channel 1: Normative processing, Channel 2: Executive resolution / velocity)
- Fixed-size **8 buckets** with Gosilang phonetic mapping (`G O S I L A N G`)
- Dynamic **slot allocation** (started as fixed, now growing lists)
- Directed **graph linking** between buckets to model statutory / dependency chains
- Basic **symbolic expression parsing** (assignment and simple expressions)
- **Bottom-up evaluation fallback** when sympy is unavailable
- **Statutory trigger detection** for s.117 / after-care eligibility
- Automatic computation / symbolic propagation of values (e.g. recovery amounts) from linked buckets
- Graph traversal to show resolution chain length

### Current demo output (Feb 2026)

```text
Creating TridentNode...
Inserting expressions...
Linking buckets...
Resolving...
{
    'authority': 'Channel_2_Velocity',
    'bucket': 0,
    'computed_values': {
        'recovery': {
            'symbolic': 'recovery_amount = 10000 + 2500 * months_delayed'
        }
    },
    'deadline': '2026-03-31',
    'status': 'discharge_eligible'
}

Graph traversal from bucket 0:
Chain length: 2 buckets
```

(When `sympy` is available → actual numeric evaluation: `10000 + 2500 × months_delayed`)

## Project Goals Demonstrated

- Model **legislative/statutory intent** as traversable graph data
- Separate **input → processing → resolution** phases (tripolar design)
- Support both **symbolic** and **numeric** resolution paths
- Allow dynamic context variables (delays, rates, dates, etc.)
- Keep structure auditable (bucket IDs, relations, channel roles)

## Current Limitations

- Parser is very basic (only simple assignment and flat expressions)
- No real bottom-up AST walking yet (only top-down token split)
- No conflict detection / re-lexicalization between channels
- No persistent storage or serialization (buckets are in-memory only)
- Symbolic evaluation falls back to string when sympy is missing

## Next Possible Steps

- Improve expression parser (recursive descent or use existing library)
- Add proper bottom-up / post-order evaluation of AST
- Implement multi-variable assignments and let-style bindings
- Add date / time calculations (days since detention → multiplier)
- Support multiple statutory outcomes / rule tables
- Export resolution path as JSON / Markdown report
- Add unit tests for channel coordination and graph consistency

## Usage Example (minimal)

```python
trident = TridentNode(bucket_count=8)

trident.insert_symbolic("s.117_after_care_eligible = True", 0)
trident.insert_symbolic("recovery_amount = 10000 + 2500 * months_delayed", 1)

trident.link_buckets(0, 1, "enables")

context = {'months_delayed': 5}   # or use sympy Symbol if available

result = trident.resolve(0, context_variables=context)
print(result)
```

## License

MIT – feel free to use, fork, adapt.

Created as part of exploratory conversations around symbolic intent modeling, constitutional frameworks and s.117 after-care automation (Feb 2026).

---
Last updated: February 2026
