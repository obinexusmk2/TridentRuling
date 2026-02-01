# Complete fixed version – includes missing methods

try:
    from sympy import sympify, Symbol, SympifyError
    print("sympy imported successfully")
except ImportError:
    print("sympy not available in this environment – using fallback mode")
    sympify = None
    Symbol = None
    SympifyError = Exception


class SymbolicExpression:
    def __init__(self, expression):
        self.raw = expression.strip()
        self.tokens = self._lexical_analysis(self.raw)
        self.ast = self.top_down_parse()
        
    def _lexical_analysis(self, expr):
        import re
        return re.findall(r'\d+\.?\d*|[a-zA-Z_]\w*|[=+\-*/()^]', expr)

    def top_down_parse(self):
        if not self.tokens:
            return None
        
        if '=' in self.tokens:
            idx = self.tokens.index('=')
            left = self.tokens[idx-1]
            right_tokens = self.tokens[idx+1:]
            return {
                'type': 'assign',
                'left': left,
                'right': ' '.join(right_tokens),
                'channel': 0
            }
        else:
            return {
                'type': 'expression',
                'value': ' '.join(self.tokens),
                'channel': 0
            }

    def get_sympy_expr(self):
        if not self.ast or sympify is None:
            return None
            
        if self.ast['type'] == 'assign':
            expr_str = self.ast['right']
        else:
            expr_str = self.ast['value']
            
        try:
            expr_str = expr_str.replace('^', '**')
            return sympify(expr_str)
        except:
            return None


class Channel:
    def __init__(self, channel_id):
        self.id = channel_id
        self.slotted = False
        self.buffer = []
        self.authority = channel_id
        self.role = {
            0: "lexical_ingestion",
            1: "normative_processing",
            2: "executive_resolution"
        }[channel_id]
    
    def allocate_slot(self, bucket_index, data):
        self.slotted = True
        self.buffer.append({'bucket': bucket_index, 'data': data})
        return True


class TridentNode:
    def __init__(self, data=None, bucket_count=8):
        self.data = data
        self.graph = {}
        self.buckets = []
        self.slots = [[] for _ in range(bucket_count)]
        self.channels = [Channel(0), Channel(1), Channel(2)]
        
        for i in range(bucket_count):
            bucket = {
                'id': i,
                'content': None,
                'metadata': {
                    'phonetic_hash': ['G','O','S','I','L','A','N','G'][i],
                    'statutory_ref': None
                }
            }
            self.buckets.append(bucket)

    def insert_symbolic(self, expression, bucket_idx=0):
        if bucket_idx >= len(self.buckets):
            raise IndexError("Bucket index out of range")
            
        sym = SymbolicExpression(expression)
        
        self.channels[0].allocate_slot(bucket_idx, expression)
        self.channels[1].allocate_slot(bucket_idx, sym.ast)
        
        self.buckets[bucket_idx]['content'] = sym
        self.buckets[bucket_idx]['metadata']['statutory_ref'] = expression
        
        return sym

    def link_buckets(self, from_idx, to_idx, relation="depends"):
        """Create directed link from one bucket to another"""
        if from_idx >= len(self.buckets) or to_idx >= len(self.buckets):
            raise IndexError("Bucket index out of range")
            
        if from_idx not in self.graph:
            self.graph[from_idx] = []
        self.graph[from_idx].append({'to': to_idx, 'relation': relation})

    def traverse_graph(self, start_idx=0):
        """Return list of buckets reachable from start_idx (DFS)"""
        if start_idx >= len(self.buckets):
            return []
            
        visited = set()
        result = []
        
        def _traverse(idx):
            if idx in visited or idx >= len(self.buckets):
                return
            visited.add(idx)
            result.append(self.buckets[idx])
            
            if idx in self.graph:
                for edge in self.graph[idx]:
                    _traverse(edge['to'])
        
        _traverse(start_idx)
        return result

    def evaluate_bucket_expression(self, bucket_idx, variables=None):
        if bucket_idx >= len(self.buckets):
            return None, None
            
        bucket = self.buckets[bucket_idx]
        if not bucket['content']:
            return None, None
            
        sym_expr = bucket['content'].get_sympy_expr()
        if sym_expr is None:
            return None, bucket['content'].raw if bucket['content'] else None
            
        try:
            if variables is None:
                variables = {}
            numerical = float(sym_expr.evalf(subs=variables))
            return numerical, sym_expr
        except Exception:
            return None, sym_expr

    def resolve(self, bucket_idx=0, context_variables=None):
        if bucket_idx >= len(self.buckets):
            return {'status': 'invalid_index'}
            
        bucket = self.buckets[bucket_idx]
        if not bucket['content']:
            return {'status': 'empty', 'bucket': bucket_idx}
            
        raw_lower = bucket['content'].raw.lower()
        self.channels[2].allocate_slot(bucket_idx, "RESOLVED")
        
        outcome = {
            'status': 'pending',
            'bucket': bucket_idx,
            'computed_values': {}
        }
        
        # Statutory trigger
        if any(kw in raw_lower for kw in ['s.117', 'after-care', 'aftercare', 's117']):
            outcome.update({
                'status': 'discharge_eligible',
                'deadline': '2026-03-31',
                'authority': 'Channel_2_Velocity'
            })
            
            # Try to compute from next bucket if linked
            if bucket_idx + 1 < len(self.buckets) and self.buckets[bucket_idx + 1]['content']:
                value, symbolic = self.evaluate_bucket_expression(
                    bucket_idx + 1,
                    variables=context_variables
                )
                if value is not None:
                    outcome['savings_recovery'] = value
                    outcome['computed_values']['recovery'] = {
                        'value': value,
                        'expression': str(symbolic)
                    }
                elif symbolic:
                    outcome['computed_values']['recovery'] = {
                        'symbolic': str(symbolic)
                    }
        
        return outcome


# ────────────────────────────────────────────────
#                  TEST BLOCK
# ────────────────────────────────────────────────

if __name__ == "__main__":
    print("Creating TridentNode...")
    trident = TridentNode("Mental_Health_Act_1983_s117", bucket_count=8)

    print("Inserting expressions...")
    trident.insert_symbolic("s.117_after_care_eligible = True", 0)
    trident.insert_symbolic("recovery_amount = 10000 + 2500 * months_delayed", 1)

    print("Linking buckets...")
    trident.link_buckets(0, 1, "enables")

    print("Resolving...")
    context = {Symbol('months_delayed'): 4} if Symbol else {'months_delayed': 4}
    result = trident.resolve(0, context_variables=context)
    
    import pprint
    pprint.pprint(result)

    print("\nGraph traversal from bucket 0:")
    chain = trident.traverse_graph(0)
    print(f"Chain length: {len(chain)} buckets")