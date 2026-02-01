"""
TridentNode Enhanced Implementation
====================================
Symbolic Expression & Statutory Resolution System with improved features:
- Enhanced expression parsing with precedence handling
- Bottom-up AST evaluation
- Conflict detection between channels
- JSON serialization support
- Comprehensive logging
- Extended statutory rule engine
"""

import json
import re
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum

try:
    from sympy import sympify, Symbol, SympifyError
    SYMPY_AVAILABLE = True
except ImportError:
    sympify = None
    Symbol = None
    SympifyError = Exception
    SYMPY_AVAILABLE = False


class ChannelRole(Enum):
    """Tripolar channel roles"""
    LEXICAL_INGESTION = 0      # Input validation and tokenization
    NORMATIVE_PROCESSING = 1   # Statutory interpretation and parsing
    EXECUTIVE_RESOLUTION = 2   # Execution and final resolution


class TokenType(Enum):
    """Token types for enhanced lexical analysis"""
    NUMBER = "NUMBER"
    IDENTIFIER = "IDENTIFIER"
    OPERATOR = "OPERATOR"
    ASSIGN = "ASSIGN"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    COMPARISON = "COMPARISON"
    BOOLEAN = "BOOLEAN"


class Token:
    """Enhanced token with type information"""
    def __init__(self, type_: TokenType, value: Any, position: int = 0):
        self.type = type_
        self.value = value
        self.position = position
    
    def __repr__(self):
        return f"Token({self.type.value}, {self.value})"


class EnhancedLexer:
    """Improved lexical analyzer with better tokenization"""
    
    OPERATORS = {'+', '-', '*', '/', '^', '**'}
    COMPARISONS = {'==', '!=', '<', '>', '<=', '>='}
    BOOLEANS = {'True', 'False', 'true', 'false'}
    
    def __init__(self, expression: str):
        self.expression = expression.strip()
        self.position = 0
        self.tokens = []
    
    def tokenize(self) -> List[Token]:
        """Convert expression into tokens with type information"""
        # Updated pattern to handle identifiers with dots (like s.117)
        pattern = r'(\d+\.?\d*|[a-zA-Z_][\w.]*|==|!=|<=|>=|[=+\-*/()^<>])'
        matches = re.finditer(pattern, self.expression)
        
        for match in matches:
            value = match.group(0)
            pos = match.start()
            
            if re.match(r'\d+\.?\d*', value):
                token_type = TokenType.NUMBER
                value = float(value) if '.' in value else int(value)
            elif value == '=':
                token_type = TokenType.ASSIGN
            elif value in self.OPERATORS:
                token_type = TokenType.OPERATOR
            elif value in self.COMPARISONS:
                token_type = TokenType.COMPARISON
            elif value == '(':
                token_type = TokenType.LPAREN
            elif value == ')':
                token_type = TokenType.RPAREN
            elif value in self.BOOLEANS:
                token_type = TokenType.BOOLEAN
                value = value.lower() == 'true'
            else:
                token_type = TokenType.IDENTIFIER
            
            self.tokens.append(Token(token_type, value, pos))
        
        return self.tokens


class ASTNode:
    """Abstract Syntax Tree node for bottom-up evaluation"""
    def __init__(self, node_type: str, value: Any = None, children: List['ASTNode'] = None):
        self.type = node_type
        self.value = value
        self.children = children or []
    
    def __repr__(self):
        if self.children:
            return f"ASTNode({self.type}, {self.value}, children={len(self.children)})"
        return f"ASTNode({self.type}, {self.value})"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            'type': self.type,
            'value': self.value,
            'children': [child.to_dict() for child in self.children]
        }


class EnhancedParser:
    """Recursive descent parser with operator precedence"""
    
    PRECEDENCE = {
        '+': 1, '-': 1,
        '*': 2, '/': 2,
        '^': 3, '**': 3
    }
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def current_token(self) -> Optional[Token]:
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None
    
    def consume(self) -> Token:
        token = self.current_token()
        self.position += 1
        return token
    
    def parse(self) -> ASTNode:
        """Parse tokens into AST"""
        if not self.tokens:
            return None
        
        # Check for assignment
        if self._is_assignment():
            return self._parse_assignment()
        
        # Otherwise parse as expression
        return self._parse_expression()
    
    def _is_assignment(self) -> bool:
        """Check if this is an assignment statement"""
        for token in self.tokens:
            if token.type == TokenType.ASSIGN:
                return True
        return False
    
    def _parse_assignment(self) -> ASTNode:
        """Parse assignment: identifier = expression"""
        identifier = self.consume()
        if identifier.type != TokenType.IDENTIFIER:
            raise ValueError(f"Expected identifier, got {identifier}")
        
        assign_token = self.consume()
        if assign_token.type != TokenType.ASSIGN:
            raise ValueError(f"Expected '=', got {assign_token}")
        
        expr = self._parse_expression()
        
        return ASTNode('assignment', identifier.value, [expr])
    
    def _parse_expression(self) -> ASTNode:
        """Parse expression with operator precedence"""
        return self._parse_binary_op(0)
    
    def _parse_binary_op(self, min_precedence: int) -> ASTNode:
        """Parse binary operations with precedence climbing"""
        left = self._parse_primary()
        
        while True:
            token = self.current_token()
            if not token or token.type not in [TokenType.OPERATOR, TokenType.COMPARISON]:
                break
            
            op = token.value
            precedence = self.PRECEDENCE.get(op, 0)
            
            if precedence < min_precedence:
                break
            
            self.consume()
            right = self._parse_binary_op(precedence + 1)
            left = ASTNode('binary_op', op, [left, right])
        
        return left
    
    def _parse_primary(self) -> ASTNode:
        """Parse primary expressions (numbers, identifiers, parentheses)"""
        token = self.current_token()
        
        if not token:
            raise ValueError("Unexpected end of expression")
        
        if token.type == TokenType.NUMBER:
            self.consume()
            return ASTNode('number', token.value)
        
        if token.type == TokenType.IDENTIFIER:
            self.consume()
            return ASTNode('identifier', token.value)
        
        if token.type == TokenType.BOOLEAN:
            self.consume()
            return ASTNode('boolean', token.value)
        
        if token.type == TokenType.LPAREN:
            self.consume()
            expr = self._parse_expression()
            rparen = self.consume()
            if rparen.type != TokenType.RPAREN:
                raise ValueError("Expected ')'")
            return expr
        
        raise ValueError(f"Unexpected token: {token}")


class SymbolicExpression:
    """Enhanced symbolic expression with bottom-up evaluation"""
    
    def __init__(self, expression: str):
        self.raw = expression.strip()
        self.lexer = EnhancedLexer(self.raw)
        self.tokens = self.lexer.tokenize()
        self.parser = EnhancedParser(self.tokens)
        self.ast = self.parser.parse()
    
    def evaluate_bottom_up(self, variables: Dict[str, Any] = None) -> Any:
        """Bottom-up AST evaluation (post-order traversal)"""
        if not self.ast:
            return None
        
        variables = variables or {}
        
        def _eval(node: ASTNode) -> Any:
            if node.type == 'number':
                return node.value
            
            if node.type == 'identifier':
                if node.value in variables:
                    return variables[node.value]
                # Return as Symbol if sympy available
                if SYMPY_AVAILABLE:
                    return Symbol(node.value)
                return node.value
            
            if node.type == 'boolean':
                return node.value
            
            if node.type == 'assignment':
                # Evaluate right side
                value = _eval(node.children[0])
                variables[node.value] = value
                return value
            
            if node.type == 'binary_op':
                left = _eval(node.children[0])
                right = _eval(node.children[1])
                op = node.value
                
                # Handle symbolic operations
                if SYMPY_AVAILABLE and (isinstance(left, Symbol) or isinstance(right, Symbol)):
                    return self._symbolic_op(left, right, op)
                
                # Numeric operations
                return self._numeric_op(left, right, op)
            
            return None
        
        return _eval(self.ast)
    
    def _numeric_op(self, left: Any, right: Any, op: str) -> Any:
        """Perform numeric operations"""
        ops = {
            '+': lambda a, b: a + b,
            '-': lambda a, b: a - b,
            '*': lambda a, b: a * b,
            '/': lambda a, b: a / b if b != 0 else float('inf'),
            '^': lambda a, b: a ** b,
            '**': lambda a, b: a ** b,
        }
        return ops.get(op, lambda a, b: None)(left, right)
    
    def _symbolic_op(self, left: Any, right: Any, op: str) -> Any:
        """Perform symbolic operations with sympy"""
        if not SYMPY_AVAILABLE:
            return f"{left} {op} {right}"
        
        ops = {
            '+': lambda a, b: a + b,
            '-': lambda a, b: a - b,
            '*': lambda a, b: a * b,
            '/': lambda a, b: a / b,
            '^': lambda a, b: a ** b,
            '**': lambda a, b: a ** b,
        }
        return ops.get(op, lambda a, b: None)(left, right)
    
    def to_sympy(self) -> Any:
        """Convert to sympy expression if available"""
        if not SYMPY_AVAILABLE or not self.ast:
            return None
        
        try:
            expr_str = self.raw
            if '=' in expr_str:
                expr_str = expr_str.split('=', 1)[1].strip()
            expr_str = expr_str.replace('^', '**')
            return sympify(expr_str)
        except:
            return None


class Channel:
    """Enhanced channel with conflict detection"""
    
    def __init__(self, channel_id: int):
        self.id = channel_id
        self.role = ChannelRole(channel_id)
        self.slotted = False
        self.buffer = []
        self.authority = channel_id
        self.conflicts = []
    
    def allocate_slot(self, bucket_index: int, data: Any) -> bool:
        """Allocate slot and check for conflicts"""
        # Check if bucket already has data in this channel
        existing = [b for b in self.buffer if b['bucket'] == bucket_index]
        if existing:
            self.conflicts.append({
                'bucket': bucket_index,
                'existing': existing[0]['data'],
                'new': data,
                'timestamp': datetime.now().isoformat()
            })
        
        self.slotted = True
        self.buffer.append({
            'bucket': bucket_index,
            'data': data,
            'timestamp': datetime.now().isoformat()
        })
        return True
    
    def get_conflicts(self) -> List[Dict]:
        """Return list of detected conflicts"""
        return self.conflicts


class StatutoryRule:
    """Represents a statutory rule with conditions and outcomes"""
    
    def __init__(self, name: str, section: str, conditions: Dict[str, Any], outcomes: Dict[str, Any]):
        self.name = name
        self.section = section
        self.conditions = conditions
        self.outcomes = outcomes
    
    def matches(self, context: Dict[str, Any]) -> bool:
        """Check if context matches rule conditions"""
        for key, expected in self.conditions.items():
            if key not in context:
                return False
            if callable(expected):
                if not expected(context[key]):
                    return False
            elif context[key] != expected:
                return False
        return True
    
    def apply(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply rule outcomes to context"""
        result = dict(self.outcomes)
        
        # Evaluate dynamic outcomes
        for key, value in result.items():
            if callable(value):
                result[key] = value(context)
        
        return result


class StatutoryEngine:
    """Rule engine for statutory interpretation"""
    
    def __init__(self):
        self.rules = []
        self._initialize_default_rules()
    
    def _initialize_default_rules(self):
        """Initialize default Mental Health Act rules"""
        
        # Mental Health Act 1983 s.117 After-care
        s117_rule = StatutoryRule(
            name="s117_aftercare",
            section="Mental Health Act 1983 s.117",
            conditions={
                's117_eligible': True,
                'section_type': lambda x: x in ['3', '37', '47', '48']
            },
            outcomes={
                'status': 'discharge_eligible',
                'aftercare_required': True,
                'authority': 'Local Social Services Authority',
                'deadline': lambda ctx: (datetime.now() + timedelta(days=28)).strftime('%Y-%m-%d')
            }
        )
        self.add_rule(s117_rule)
        
        # Recovery calculation rule
        recovery_rule = StatutoryRule(
            name="financial_recovery",
            section="Recovery Calculation",
            conditions={
                'recovery_eligible': True,
                'months_delayed': lambda x: isinstance(x, (int, float))
            },
            outcomes={
                'base_amount': 10000,
                'monthly_penalty': 2500,
                'total_recovery': lambda ctx: 10000 + 2500 * ctx.get('months_delayed', 0)
            }
        )
        self.add_rule(recovery_rule)
    
    def add_rule(self, rule: StatutoryRule):
        """Add a statutory rule"""
        self.rules.append(rule)
    
    def evaluate(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate all matching rules"""
        results = []
        for rule in self.rules:
            if rule.matches(context):
                outcome = rule.apply(context)
                outcome['rule_name'] = rule.name
                outcome['section'] = rule.section
                results.append(outcome)
        return results


class TridentNode:
    """
    Enhanced Constitutional Data Structure
    Features:
    - Tripolar governance (Input → Processing → Resolution)
    - Bottom-up AST evaluation
    - Conflict detection
    - Statutory rule engine
    - JSON serialization
    - Comprehensive logging
    """
    
    def __init__(self, data: str = None, bucket_count: int = 8):
        self.data = data
        self.bucket_count = bucket_count
        self.buckets = []
        self.graph = {}
        self.channels = [Channel(i) for i in range(3)]
        self.statutory_engine = StatutoryEngine()
        self.log = []
        
        # Initialize buckets with Gosilang phonetic mapping
        phonetic_map = ['G', 'O', 'S', 'I', 'L', 'A', 'N', 'G']
        for i in range(bucket_count):
            bucket = {
                'id': i,
                'content': None,
                'metadata': {
                    'phonetic_hash': phonetic_map[i],
                    'statutory_ref': None,
                    'created_at': datetime.now().isoformat()
                }
            }
            self.buckets.append(bucket)
        
        self._log(f"TridentNode initialized with {bucket_count} buckets")
    
    def _log(self, message: str):
        """Add entry to internal log"""
        self.log.append({
            'timestamp': datetime.now().isoformat(),
            'message': message
        })
    
    def insert_symbolic(self, expression: str, bucket_idx: int = 0) -> SymbolicExpression:
        """Process expression through Channel 0 → Channel 1"""
        if bucket_idx >= len(self.buckets):
            raise IndexError(f"Bucket index {bucket_idx} exceeds capacity {len(self.buckets)}")
        
        self._log(f"Inserting expression into bucket {bucket_idx}: {expression}")
        
        # Channel 0: Lexical ingestion
        self.channels[0].allocate_slot(bucket_idx, expression)
        
        # Create symbolic expression
        sym = SymbolicExpression(expression)
        
        # Channel 1: Normative processing
        self.channels[1].allocate_slot(bucket_idx, sym.ast.to_dict() if sym.ast else None)
        
        # Store in bucket
        self.buckets[bucket_idx]['content'] = sym
        self.buckets[bucket_idx]['metadata']['statutory_ref'] = expression
        
        return sym
    
    def link_buckets(self, from_idx: int, to_idx: int, relation: str = "depends"):
        """Create directed graph link"""
        if from_idx >= len(self.buckets) or to_idx >= len(self.buckets):
            raise IndexError("Bucket index out of range")
        
        if from_idx not in self.graph:
            self.graph[from_idx] = []
        
        self.graph[from_idx].append({
            'to': to_idx,
            'relation': relation,
            'created_at': datetime.now().isoformat()
        })
        
        self._log(f"Linked bucket {from_idx} → {to_idx} ({relation})")
    
    def traverse_graph(self, start_idx: int = 0) -> List[Dict]:
        """DFS traversal from start bucket"""
        if start_idx >= len(self.buckets):
            return []
        
        visited = set()
        result = []
        
        def _traverse(idx: int):
            if idx in visited or idx >= len(self.buckets):
                return
            visited.add(idx)
            result.append(self.buckets[idx])
            
            if idx in self.graph:
                for edge in self.graph[idx]:
                    _traverse(edge['to'])
        
        _traverse(start_idx)
        return result
    
    def evaluate_bucket(self, bucket_idx: int, variables: Dict[str, Any] = None) -> Tuple[Any, Any]:
        """Evaluate bucket expression using bottom-up AST evaluation"""
        if bucket_idx >= len(self.buckets):
            return None, None
        
        bucket = self.buckets[bucket_idx]
        if not bucket['content']:
            return None, None
        
        sym_expr = bucket['content']
        
        # Bottom-up evaluation
        try:
            value = sym_expr.evaluate_bottom_up(variables or {})
            symbolic = sym_expr.to_sympy()
            return value, symbolic
        except Exception as e:
            self._log(f"Evaluation error in bucket {bucket_idx}: {str(e)}")
            return None, None
    
    def resolve(self, bucket_idx: int = 0, context_variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Channel 2 (Velocity): Execute resolution with statutory engine"""
        if bucket_idx >= len(self.buckets):
            return {'status': 'invalid_index', 'bucket': bucket_idx}
        
        bucket = self.buckets[bucket_idx]
        if not bucket['content']:
            return {'status': 'empty', 'bucket': bucket_idx}
        
        self._log(f"Resolving bucket {bucket_idx}")
        
        # Channel 2: Executive resolution
        self.channels[2].allocate_slot(bucket_idx, "RESOLVED")
        
        # Build context for statutory engine
        context = context_variables or {}
        raw_lower = bucket['content'].raw.lower()
        
        # Detect statutory triggers
        if any(kw in raw_lower for kw in ['s.117', 's117', 'after-care', 'aftercare']):
            context['s117_eligible'] = True
            context['section_type'] = '3'  # Default section
        
        if 'recovery' in raw_lower or 'months_delayed' in raw_lower:
            context['recovery_eligible'] = True
        
        # Evaluate linked buckets
        computed_values = {}
        chain = self.traverse_graph(bucket_idx)
        
        for linked_bucket in chain[1:]:  # Skip first (current) bucket
            value, symbolic = self.evaluate_bucket(linked_bucket['id'], context)
            if value is not None or symbolic is not None:
                key = linked_bucket['metadata'].get('statutory_ref', f"bucket_{linked_bucket['id']}")
                computed_values[key] = {
                    'value': value,
                    'symbolic': str(symbolic) if symbolic else None
                }
        
        # Apply statutory rules
        statutory_outcomes = self.statutory_engine.evaluate(context)
        
        # Build result
        result = {
            'status': 'resolved',
            'bucket': bucket_idx,
            'authority': f"Channel_{self.channels[2].role.value}_Velocity",
            'timestamp': datetime.now().isoformat(),
            'computed_values': computed_values,
            'statutory_outcomes': statutory_outcomes,
            'chain_length': len(chain)
        }
        
        return result
    
    def get_conflicts(self) -> Dict[int, List[Dict]]:
        """Get all channel conflicts"""
        conflicts = {}
        for channel in self.channels:
            if channel.conflicts:
                conflicts[channel.id] = channel.conflicts
        return conflicts
    
    def to_json(self) -> str:
        """Serialize to JSON"""
        data = {
            'bucket_count': self.bucket_count,
            'buckets': [
                {
                    'id': b['id'],
                    'has_content': b['content'] is not None,
                    'expression': b['content'].raw if b['content'] else None,
                    'metadata': b['metadata']
                }
                for b in self.buckets
            ],
            'graph': self.graph,
            'conflicts': self.get_conflicts(),
            'log': self.log
        }
        return json.dumps(data, indent=2)
    
    def export_markdown(self) -> str:
        """Export resolution path as markdown report"""
        lines = [
            "# TridentNode Resolution Report",
            f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"\n## Configuration",
            f"- Buckets: {self.bucket_count}",
            f"- Sympy Available: {SYMPY_AVAILABLE}",
            "\n## Bucket Contents\n"
        ]
        
        for bucket in self.buckets:
            lines.append(f"### Bucket {bucket['id']} ({bucket['metadata']['phonetic_hash']})")
            if bucket['content']:
                lines.append(f"- Expression: `{bucket['content'].raw}`")
            else:
                lines.append("- Empty")
            lines.append("")
        
        if self.graph:
            lines.append("## Graph Structure\n")
            for from_idx, edges in self.graph.items():
                for edge in edges:
                    lines.append(f"- Bucket {from_idx} → Bucket {edge['to']} ({edge['relation']})")
            lines.append("")
        
        conflicts = self.get_conflicts()
        if conflicts:
            lines.append("## Conflicts Detected\n")
            for channel_id, conflict_list in conflicts.items():
                lines.append(f"### Channel {channel_id}")
                for conflict in conflict_list:
                    lines.append(f"- Bucket {conflict['bucket']}: {conflict['timestamp']}")
            lines.append("")
        
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════
#                         DEMO & TESTS
# ═══════════════════════════════════════════════════════════════

def demo_basic_usage():
    """Demonstrate basic TridentNode usage"""
    print("=" * 60)
    print("DEMO 1: Basic Expression Evaluation")
    print("=" * 60)
    
    trident = TridentNode(bucket_count=8)
    
    # Insert simple expression
    trident.insert_symbolic("x = 10 + 5 * 2", 0)
    
    result = trident.resolve(0)
    print(json.dumps(result, indent=2))
    print()


def demo_statutory_resolution():
    """Demonstrate Mental Health Act s.117 resolution"""
    print("=" * 60)
    print("DEMO 2: Mental Health Act s.117 Resolution")
    print("=" * 60)
    
    trident = TridentNode("MHA_1983_s117", bucket_count=8)
    
    # Bucket 0: s.117 eligibility
    trident.insert_symbolic("s.117_after_care_eligible = True", 0)
    
    # Bucket 1: Recovery calculation
    trident.insert_symbolic("recovery_amount = 10000 + 2500 * months_delayed", 1)
    
    # Link buckets
    trident.link_buckets(0, 1, "enables")
    
    # Resolve with context
    context = {'months_delayed': 4}
    result = trident.resolve(0, context_variables=context)
    
    print(json.dumps(result, indent=2))
    print()


def demo_graph_traversal():
    """Demonstrate multi-bucket graph traversal"""
    print("=" * 60)
    print("DEMO 3: Graph Traversal & Chain Resolution")
    print("=" * 60)
    
    trident = TridentNode(bucket_count=8)
    
    # Create chain: 0 → 1 → 2
    trident.insert_symbolic("base = 1000", 0)
    trident.insert_symbolic("multiplier = base * 2", 1)
    trident.insert_symbolic("total = multiplier + 500", 2)
    
    trident.link_buckets(0, 1, "feeds")
    trident.link_buckets(1, 2, "feeds")
    
    # Traverse from bucket 0
    chain = trident.traverse_graph(0)
    print(f"Chain length: {len(chain)} buckets")
    print(f"Chain: {' → '.join([str(b['id']) for b in chain])}")
    print()
    
    # Resolve
    result = trident.resolve(0, {'base': 1000})
    print(json.dumps(result, indent=2))
    print()


def demo_markdown_export():
    """Demonstrate markdown export"""
    print("=" * 60)
    print("DEMO 4: Markdown Report Export")
    print("=" * 60)
    
    trident = TridentNode(bucket_count=8)
    trident.insert_symbolic("s.117_eligible = True", 0)
    trident.insert_symbolic("recovery = 10000 + 2500 * months", 1)
    trident.link_buckets(0, 1, "triggers")
    
    markdown = trident.export_markdown()
    print(markdown)
    print()


if __name__ == "__main__":
    demo_basic_usage()
    demo_statutory_resolution()
    demo_graph_traversal()
    demo_markdown_export()
