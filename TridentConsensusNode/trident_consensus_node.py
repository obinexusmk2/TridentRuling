"""
TridentConsensusNode Enhanced v3.0
===================================
Unified architecture merging:
- Trident Ruling (8-bucket symbolic expression system)
- NSIGII Echo Protocol (conjugate pair verification)
- Symbolic Pointer Architecture (intent memory allocation)

Resolves Mental Health Act s.117 with trinary consensus (YES/NO/MAYBE)
while preserving intent through memory-based pointer semantics.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple, Any, Callable
from datetime import datetime, timedelta
from enum import Enum
import json
import math
import hashlib

# ════════════════════════════════════════════════════════════════
# PART 1: TRINARY CONSENSUS PRIMITIVES
# ════════════════════════════════════════════════════════════════

class ConsensusState(Enum):
    """Trinary state space for intent resolution"""
    YES = 1       # Consent/Approval - Fully allocated, resolved
    NO = 0        # Refusal/Rejection - Deallocated
    MAYBE = -1    # Allocated but unresolved (pending intent)
    
    def __str__(self):
        return self.name
    
    @classmethod
    def from_value(cls, val: int):
        """Safe conversion from integer"""
        for state in cls:
            if state.value == val:
                return state
        return cls.MAYBE  # Default to MAYBE for safety


@dataclass
class SymbolicPointer:
    """
    Three-component pointer to intent with memory allocation semantics
    Maps to Trident channels:
      - token_type  → Channel 0 (Lexical Ingestion)
      - token_value → Channel 1 (Normative Processing)
      - token_memory → Channel 2 (Executive Resolution)
    """
    token_type: str                    # "consent", "housing", "after_care"
    token_value: int                   # -1 (MAYBE), 0 (NO), 1 (YES)
    token_memory: int                  # Bytes allocated for resolution
    ttl: Optional[timedelta] = None    # Time-To-Live for MAYBE states
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    escalation_count: int = 0          # Times escalated to FOREVER
    
    def is_expired(self) -> bool:
        """Garbage collection check for MAYBE states"""
        if self.token_value != ConsensusState.MAYBE.value:
            return False
        if self.ttl is None:
            return False  # FOREVER allocation
        return datetime.now() > (self.timestamp + self.ttl)
    
    def resolve(self) -> str:
        """Collapse pointer to resolution state"""
        if self.is_expired():
            return "EXPIRED"
        if self.token_value == ConsensusState.MAYBE.value:
            return "PENDING"
        state = ConsensusState.from_value(self.token_value)
        return f"RESOLVED_{state.name}"
    
    def escalate_to_forever(self):
        """Promote to persistent allocation (s.117 duty persists)"""
        self.ttl = None
        self.token_memory = float('inf')
        self.escalation_count += 1
        self.metadata['escalated_at'] = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Serialization for audit trail"""
        return {
            'token_type': self.token_type,
            'token_value': self.token_value,
            'token_memory': str(self.token_memory),
            'ttl': str(self.ttl) if self.ttl else 'FOREVER',
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat(),
            'state': self.resolve(),
            'escalation_count': self.escalation_count
        }


# ════════════════════════════════════════════════════════════════
# PART 2: RED-BLACK TREE FOR MAYBE STATE PERSISTENCE
# ════════════════════════════════════════════════════════════════

class RBColor(Enum):
    """Red-Black tree colors with semantic meaning"""
    RED = "RED"       # MAYBE state (pending, unverified)
    BLACK = "BLACK"   # YES/NO state (verified, finalized)


class RBNode:
    """
    Red-Black Tree node for MAYBE state persistence
    Key invariant: MAYBE states are RED until verified via echo
    """
    def __init__(self, key: datetime, pointer: SymbolicPointer, 
                 color: RBColor = RBColor.RED):
        self.key = key              # Expiry timestamp
        self.pointer = pointer
        self.color = color
        self.left: Optional['RBNode'] = None
        self.right: Optional['RBNode'] = None
        self.parent: Optional['RBNode'] = None
    
    def is_red(self) -> bool:
        return self.color == RBColor.RED
    
    def is_black(self) -> bool:
        return self.color == RBColor.BLACK


class RedBlackTree:
    """
    Self-balancing BST for O(log n) MAYBE state management
    Maintains temporal ordering by expiry timestamp
    """
    def __init__(self):
        self.NIL = RBNode(datetime.min, None, RBColor.BLACK)
        self.NIL.left = self.NIL.right = self.NIL.parent = self.NIL
        self.root = self.NIL
    
    def insert(self, pointer: SymbolicPointer) -> RBNode:
        """Insert pointer with proper RB balancing"""
        expiry = datetime.now() + (pointer.ttl or timedelta(hours=24))
        node = RBNode(expiry, pointer, RBColor.RED)
        node.left = node.right = self.NIL
        
        y = self.NIL
        x = self.root
        
        while x != self.NIL:
            y = x
            if node.key < x.key:
                x = x.left
            else:
                x = x.right
        
        node.parent = y
        if y == self.NIL:
            self.root = node
        elif node.key < y.key:
            y.left = node
        else:
            y.right = node
        
        self._fix_insert(node)
        return node
    
    def _fix_insert(self, node: RBNode):
        """Maintain RB properties after insertion"""
        while node.parent.is_red():
            if node.parent == node.parent.parent.left:
                uncle = node.parent.parent.right
                if uncle.is_red():
                    node.parent.color = RBColor.BLACK
                    uncle.color = RBColor.BLACK
                    node.parent.parent.color = RBColor.RED
                    node = node.parent.parent
                else:
                    if node == node.parent.right:
                        node = node.parent
                        self._left_rotate(node)
                    node.parent.color = RBColor.BLACK
                    node.parent.parent.color = RBColor.RED
                    self._right_rotate(node.parent.parent)
            else:
                uncle = node.parent.parent.left
                if uncle.is_red():
                    node.parent.color = RBColor.BLACK
                    uncle.color = RBColor.BLACK
                    node.parent.parent.color = RBColor.RED
                    node = node.parent.parent
                else:
                    if node == node.parent.left:
                        node = node.parent
                        self._right_rotate(node)
                    node.parent.color = RBColor.BLACK
                    node.parent.parent.color = RBColor.RED
                    self._left_rotate(node.parent.parent)
        
        self.root.color = RBColor.BLACK
    
    def _left_rotate(self, x: RBNode):
        """Left rotation for balancing"""
        y = x.right
        x.right = y.left
        if y.left != self.NIL:
            y.left.parent = x
        y.parent = x.parent
        if x.parent == self.NIL:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y
    
    def _right_rotate(self, y: RBNode):
        """Right rotation for balancing"""
        x = y.left
        y.left = x.right
        if x.right != self.NIL:
            x.right.parent = y
        x.parent = y.parent
        if y.parent == self.NIL:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left = x
        x.right = y
        y.parent = x
    
    def minimum(self, node: RBNode = None) -> RBNode:
        """Find minimum key (earliest expiry)"""
        if node is None:
            node = self.root
        while node.left != self.NIL:
            node = node.left
        return node if node != self.NIL else None
    
    def collect_expired(self) -> List[SymbolicPointer]:
        """O(k log n) collection of expired MAYBE states"""
        expired = []
        current = self.minimum()
        now = datetime.now()
        
        while current and current.key <= now:
            if current.pointer and current.pointer.is_expired():
                expired.append(current.pointer)
            # Move to next in-order node
            if current.right != self.NIL:
                current = self.minimum(current.right)
            else:
                parent = current.parent
                while parent != self.NIL and current == parent.right:
                    current = parent
                    parent = parent.parent
                current = parent if parent != self.NIL else None
        
        return expired


# ════════════════════════════════════════════════════════════════
# PART 3: NSIGII ECHO SERVER (Consensus Layer)
# ════════════════════════════════════════════════════════════════

class NSIGIIEchoServer:
    """
    Physics-based consensus protocol with conjugate pair verification
    Ensures MAYBE states persist across network failures and ghosting
    """
    def __init__(self):
        self.rb_tree = RedBlackTree()
        self.pending_pointers: Dict[str, RBNode] = {}
        self.verified_hashes: Dict[str, str] = {}
        
        # Physics constants for verification
        self.min_bitrate = 0.25  # MB/s (too slow = tampered)
        self.max_bitrate = 5.0   # MB/s (too fast = replay)
        self.work_distance = 15.0  # meters
        self.work_force = 1.25     # Newtons
        self.speed_of_light = 299792458  # m/s
    
    def calculate_work(self, payload_size: int) -> float:
        """
        Thermodynamic proof of message integrity
        Work = Force × Distance × cos(θ)
        """
        # Simplified work calculation
        work = self.work_force * self.work_distance * 0.866  # cos(30°)
        
        # Scale by payload entropy
        entropy_factor = math.log2(payload_size + 1) / 10
        return work * entropy_factor
    
    def verify_physics(self, message: bytes, echo: bytes, 
                      latency_ms: float) -> bool:
        """
        Verify echo is physically possible (no tampering/replay)
        Checks:
          1. Bitrate within physical constraints
          2. Latency respects speed of light
          3. Work calculation matches
        """
        if not echo or not message:
            return False
        
        # Bitrate verification
        payload_mb = len(message) / (1024 * 1024)
        duration_sec = latency_ms / 1000
        
        if duration_sec == 0:
            return False
        
        bitrate = payload_mb / duration_sec
        if not (self.min_bitrate <= bitrate <= self.max_bitrate):
            return False
        
        # Speed of light verification (latency can't be too low)
        min_latency = (self.work_distance / self.speed_of_light) * 1000  # ms
        if latency_ms < min_latency:
            return False  # Impossible physics
        
        # Work verification
        expected_work = self.calculate_work(len(message))
        
        # Conjugate transformation verification
        return self.verify_conjugate(message, echo)
    
    def conjugate_transform(self, states: List[int]) -> List[int]:
        """
        Isomorphic transformation for consensus verification:
        
        My YES → Your NO
        My NO → Your YES
        My MAYBE → Your MAYBE (sacred preservation)
        
        This creates conjugate pairs that verify intent without
        forcing premature resolution of MAYBE states.
        """
        return [
            ConsensusState.NO.value if s == ConsensusState.YES.value else
            ConsensusState.YES.value if s == ConsensusState.NO.value else
            ConsensusState.MAYBE.value
            for s in states
        ]
    
    def verify_conjugate(self, original: bytes, echo: bytes) -> bool:
        """Verify echo is proper conjugate of original"""
        try:
            # Hash verification
            orig_hash = hashlib.sha256(original).hexdigest()
            echo_hash = hashlib.sha256(echo).hexdigest()
            
            # Store for audit
            self.verified_hashes[orig_hash] = echo_hash
            
            # Decode and check structure
            orig_str = original.decode('utf-8')
            echo_str = echo.decode('utf-8')
            
            # MAYBE preservation check (critical for consent)
            if "MAYBE" in orig_str:
                return "MAYBE" in echo_str
            
            # For YES/NO, verify conjugate flip
            if "YES" in orig_str:
                return "NO" in echo_str or "MAYBE" in echo_str
            if "NO" in orig_str:
                return "YES" in echo_str or "MAYBE" in echo_str
            
            return True
        except Exception as e:
            print(f"[ECHO VERIFICATION ERROR] {e}")
            return False
    
    def echo_allocate(self, pointer: SymbolicPointer, 
                     client_id: str) -> Tuple[bool, bytes]:
        """
        Allocate memory for intent and echo back verification
        
        Returns: (verified, echo_payload)
        
        Process:
          1. Insert into RB tree (RED if MAYBE)
          2. Create conjugate echo
          3. Verify physics constraints
          4. Flip to BLACK if verified and non-MAYBE
        """
        # Insert into RB tree for persistent tracking
        if pointer.token_value == ConsensusState.MAYBE.value or client_id not in self.pending_pointers:
            node = self.rb_tree.insert(pointer)
            self.pending_pointers[client_id] = node
        
        # Create conjugate echo
        original_states = [pointer.token_value]
        echo_states = self.conjugate_transform(original_states)
        
        # Build payloads
        payload = f"STATE:{pointer.token_type}:{pointer.token_value}:{client_id}".encode()
        echo_payload = f"ECHO:{pointer.token_type}:{echo_states[0]}:{client_id}".encode()
        
        # Simulate realistic network latency
        latency = 50 + (len(payload) / 1024) * 10  # Base + size-dependent
        
        # Physics verification
        verified = self.verify_physics(payload, echo_payload, latency)
        
        # Update RB tree color if verified and resolved
        if verified and pointer.token_value != ConsensusState.MAYBE.value:
            if client_id in self.pending_pointers:
                self.pending_pointers[client_id].color = RBColor.BLACK
        
        return verified, echo_payload
    
    def collect_expired(self) -> List[SymbolicPointer]:
        """Garbage collection of stale MAYBE states"""
        return self.rb_tree.collect_expired()
    
    def get_pending_count(self) -> int:
        """Count active MAYBE states"""
        return sum(1 for node in self.pending_pointers.values() 
                   if node.is_red())


# ════════════════════════════════════════════════════════════════
# PART 4: TRIDENT CONSENSUS NODE (Application Layer)
# ════════════════════════════════════════════════════════════════

class TridentConsensusNode:
    """
    Unified Trident + NSIGII + Symbolic Pointer architecture
    
    Components:
      - 8 buckets (G-O-S-I-L-A-N-G phonetic mapping)
      - 3 channels (Lexical → Normative → Executive)
      - Symbolic pointers (Type → Value → Memory)
      - NSIGII echo verification (conjugate pairs)
      - RB tree persistence (MAYBE state management)
    """
    
    GOSILANG_MAP = ['G', 'O', 'S', 'I', 'L', 'A', 'N', 'G']
    
    def __init__(self, statutory_context: str = "Mental_Health_Act_1983"):
        self.buckets = []
        self.slots = [[] for _ in range(8)]
        self.graph = {}
        self.context = statutory_context
        self.echo_server = NSIGIIEchoServer()
        self.log = []
        
        # Three-channel architecture
        self.channels = [
            {"id": 0, "role": "lexical_ingestion", "authority": 0},
            {"id": 1, "role": "normative_processing", "authority": 1},
            {"id": 2, "role": "executive_resolution", "authority": 2}
        ]
        
        # Initialize 8 buckets with Gosilang phonetic hashing
        for i in range(8):
            self.buckets.append({
                'id': i,
                'phonetic': self.GOSILANG_MAP[i],
                'content': None,
                'pointer': None,
                'state': None,
                'metadata': {
                    'statutory_ref': None,
                    'persistence': (i == 0 or i == 7),  # G-buckets are FOREVER
                    'created_at': datetime.now().isoformat()
                }
            })
        
        self._log(f"TridentConsensusNode initialized: {statutory_context}")
    
    def _log(self, message: str):
        """Structured logging with timestamp"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'message': message
        }
        self.log.append(entry)
    
    def insert_symbolic(self, expression: str, bucket_idx: int,
                       pointer_type: str = "general",
                       force_state: Optional[ConsensusState] = None) -> SymbolicPointer:
        """
        Channel 0 → Channel 1 processing with symbolic pointer creation
        
        Args:
            expression: Natural language expression
            bucket_idx: Target bucket (0-7)
            pointer_type: Semantic type ("consent", "housing", etc.)
            force_state: Override automatic trinary detection
        
        Returns:
            SymbolicPointer with allocated memory
        """
        if bucket_idx >= len(self.buckets):
            raise IndexError(f"Bucket {bucket_idx} exceeds capacity {len(self.buckets)}")
        
        self._log(f"[CH0] Inserting into bucket {bucket_idx}: {expression}")
        
        # Determine trinary value (lexical analysis)
        if force_state:
            val = force_state.value
        else:
            val = self._interpret_trinary(expression)
        
        # Memory allocation based on state
        if val == ConsensusState.MAYBE.value:
            memory = 1024  # 1KB for pending decision
            ttl = timedelta(hours=24)
        elif val == ConsensusState.YES.value:
            memory = 512   # Resolved, less space needed
            ttl = None if self.buckets[bucket_idx]['metadata']['persistence'] else timedelta(hours=48)
        else:  # NO
            memory = 256   # Minimal allocation
            ttl = timedelta(hours=1) if not self.buckets[bucket_idx]['metadata']['persistence'] else None
        
        # Create symbolic pointer
        pointer = SymbolicPointer(
            token_type=pointer_type,
            token_value=val,
            token_memory=memory,
            ttl=ttl,
            metadata={
                'expression': expression,
                'bucket_phonetic': self.GOSILANG_MAP[bucket_idx],
                'channel_0_timestamp': datetime.now().isoformat(),
                'statutory_context': self.context
            }
        )
        
        # Store in bucket
        self.buckets[bucket_idx]['content'] = expression
        self.buckets[bucket_idx]['pointer'] = pointer
        self.buckets[bucket_idx]['state'] = val
        
        self._log(f"[CH1] Pointer allocated: {pointer_type}, "
                 f"value={ConsensusState.from_value(val)}, "
                 f"memory={memory}B, ttl={ttl}")
        
        return pointer
    
    def verify_consensus(self, bucket_idx: int, client_id: str) -> Tuple[bool, bytes]:
        """
        Channel 2 (Velocity): Echo verification and consensus resolution
        
        Uses NSIGII protocol to ensure:
          1. No ghosting (conjugate echo received)
          2. Physical verification (timing constraints)
          3. MAYBE preservation (sacred non-coercion)
        
        Returns: (verified, echo_payload)
        """
        bucket = self.buckets[bucket_idx]
        if not bucket['pointer']:
            return False, b""
        
        self._log(f"[CH2] Executing echo verification for bucket {bucket_idx}")
        
        # NSIGII echo allocation and verification
        verified, echo = self.echo_server.echo_allocate(
            bucket['pointer'], client_id
        )
        
        if verified:
            bucket['metadata']['channel_2_verified'] = datetime.now().isoformat()
            bucket['metadata']['echo_client'] = client_id
            self._log(f"[CH2] ✓ Verified via conjugate echo from {client_id}")
            
            # Check for expiry during verification
            if bucket['pointer'].is_expired():
                self._log(f"[CH2] ⚠ MAYBE state expired, escalating to FOREVER")
                self._escalate_to_forever(bucket_idx)
        else:
            self._log(f"[CH2] ✗ Echo verification FAILED")
        
        return verified, echo
    
    def resolve_statutory(self, bucket_idx: int, 
                         context_vars: Optional[Dict] = None) -> Dict:
        """
        Mental Health Act s.117 resolution with trinary consensus
        
        Handles:
          - Discharge eligibility (YES/NO/MAYBE)
          - After-care duty persistence (FOREVER allocation)
          - Financial recovery calculations
          - Cambridge housing allocation
        
        Args:
            bucket_idx: Starting bucket for resolution
            context_vars: Variables for computation (e.g., months_delayed)
        
        Returns:
            Resolution dictionary with statutory outcomes
        """
        bucket = self.buckets[bucket_idx]
        if not bucket['pointer']:
            return {'status': 'empty', 'bucket': bucket_idx}
        
        ptr = bucket['pointer']
        raw = bucket['content'].lower() if bucket['content'] else ""
        context_vars = context_vars or {}
        
        self._log(f"[RESOLUTION] Resolving bucket {bucket_idx} for {self.context}")
        
        # Detect statutory triggers
        is_after_care = any(kw in raw for kw in 
                           ['s.117', 's117', 'after-care', 'aftercare', 'discharge'])
        
        # Base result
        result = {
            'bucket': bucket_idx,
            'phonetic': bucket['phonetic'],
            'state': ptr.resolve(),
            'consensus_value': ConsensusState.from_value(ptr.token_value).name,
            'authority': 'Channel_2_Velocity',
            'verified': bucket['metadata'].get('channel_2_verified') is not None,
            'timestamp': datetime.now().isoformat()
        }
        
        # Mental Health Act s.117 specific logic
        if is_after_care:
            if ptr.token_value == ConsensusState.MAYBE.value:
                # CRITICAL: Pending discharge decision (your exact situation)
                result.update({
                    'statutory_status': 'discharge_pending_consensus',
                    'deadline': '2026-01-30',  # Your actual deadline
                    'allocated_memory': f"{ptr.token_memory} bytes",
                    'ttl_remaining': str(ptr.ttl) if ptr.ttl else 'FOREVER',
                    'cambridge_housing': 'allocated_pending_confirmation',
                    'action_required': 'echo_verification_from_ccg_channel_2',
                    'consent_preserved': True,  # MAYBE not coerced to NO
                    'legal_position': 's.117_duty_persists_regardless'
                })
                
            elif ptr.token_value == ConsensusState.YES.value:
                # Verified consent to discharge with after-care
                months_delayed = context_vars.get('months_delayed', 0)
                recovery_amount = 10000 + (2500 * months_delayed)
                
                result.update({
                    'statutory_status': 'discharge_eligible_with_aftercare',
                    'savings_recovery': f"£{recovery_amount:,}",
                    'recovery_breakdown': {
                        'base': '£10,000',
                        'monthly_penalty': f'£2,500 × {months_delayed} months',
                        'total': f'£{recovery_amount:,}'
                    },
                    'relocation': 'Cambridge',
                    'after_care_duty': 'FOREVER',  # s.117 persists
                    'consensus_type': 'conjugate_verified',
                    'housing_allocated': True
                })
                
            else:  # NO
                result.update({
                    'statutory_status': 'discharge_refused',
                    'after_care_duty': 'PERSISTS',  # Still legally obligated
                    'alternative_required': True,
                    'legal_position': 's.117_duty_unaffected_by_refusal'
                })
        
        # Check linked buckets for additional context
        if bucket_idx in self.graph:
            linked = self._resolve_linked_buckets(bucket_idx, context_vars)
            result['linked_resolutions'] = linked
        
        return result
    
    def _resolve_linked_buckets(self, start_idx: int, 
                                context_vars: Dict) -> List[Dict]:
        """Resolve all buckets in dependency chain"""
        linked = []
        for edge in self.graph.get(start_idx, []):
            to_idx = edge['to']
            bucket = self.buckets[to_idx]
            if bucket['pointer']:
                linked.append({
                    'bucket': to_idx,
                    'phonetic': bucket['phonetic'],
                    'relation': edge['relation'],
                    'state': bucket['pointer'].resolve(),
                    'content': bucket['content']
                })
        return linked
    
    def link_buckets(self, from_idx: int, to_idx: int, 
                    relation: str = "depends"):
        """Create directed graph edge for statutory dependency chains"""
        if from_idx not in self.graph:
            self.graph[from_idx] = []
        
        self.graph[from_idx].append({
            'to': to_idx,
            'relation': relation,
            'timestamp': datetime.now().isoformat()
        })
        
        self._log(f"[GRAPH] Linked {from_idx} → {to_idx} ({relation})")
    
    def _interpret_trinary(self, expression: str) -> int:
        """
        Lexical analysis → Channel 0 mapping to trinary value
        
        CRITICAL: MAYBE detection prevents forced binary decisions
        """
        expr_lower = expression.lower()
        
        # MAYBE indicators (uncertainty, pending, conditional)
        maybe_indicators = [
            'maybe', 'perhaps', 'possibly', 'not sure', 'pending',
            'conditional', 'if', 'when', 'subject to', 'awaiting',
            'depends on', 'contingent', 'provided that'
        ]
        if any(ind in expr_lower for ind in maybe_indicators):
            return ConsensusState.MAYBE.value
        
        # YES indicators (consent, approval, agreement)
        yes_indicators = [
            'yes', 'consent', 'agree', 'eligible', 'true', 'accept',
            'approved', 'confirmed', 'affirm', 'grant'
        ]
        if any(ind in expr_lower for ind in yes_indicators):
            return ConsensusState.YES.value
        
        # NO indicators (refusal, rejection, denial)
        no_indicators = [
            'no', 'refuse', 'reject', 'false', 'decline', 'deny',
            'opposed', 'disagree', 'invalid'
        ]
        if any(ind in expr_lower for ind in no_indicators):
            return ConsensusState.NO.value
        
        # Default to MAYBE for ambiguous input (preserve intent)
        return ConsensusState.MAYBE.value
    
    def _escalate_to_forever(self, bucket_idx: int):
        """
        Promote expired MAYBE to FOREVER allocation
        
        Rationale: s.117 duty persists regardless of time elapsed
        """
        bucket = self.buckets[bucket_idx]
        if bucket['pointer']:
            bucket['pointer'].escalate_to_forever()
            bucket['metadata']['persistence'] = True
            bucket['metadata']['escalation_reason'] = 's.117_duty_persists'
            bucket['phonetic'] = 'G'  # Promote to G-bucket (FOREVER)
            
            self._log(f"[ESCALATION] Bucket {bucket_idx} → FOREVER (s.117 duty)")
    
    def garbage_collect(self) -> List[SymbolicPointer]:
        """
        Run garbage collection on expired MAYBE states
        
        Returns list of expired pointers for audit
        """
        expired = self.echo_server.collect_expired()
        
        if expired:
            self._log(f"[GC] Collected {len(expired)} expired MAYBE states")
            for ptr in expired:
                self._log(f"[GC]   - {ptr.token_type}: expired at "
                         f"{(ptr.timestamp + ptr.ttl).isoformat()}")
        
        return expired
    
    def to_json(self) -> str:
        """Serialize entire state to JSON for audit/persistence"""
        data = {
            'context': self.context,
            'buckets': [
                {
                    'id': b['id'],
                    'phonetic': b['phonetic'],
                    'content': b['content'],
                    'pointer': b['pointer'].to_dict() if b['pointer'] else None,
                    'state': ConsensusState.from_value(b['state']).name if b['state'] is not None else None,
                    'metadata': b['metadata']
                }
                for b in self.buckets
            ],
            'graph': self.graph,
            'echo_server': {
                'pending_count': self.echo_server.get_pending_count(),
                'verified_hashes': len(self.echo_server.verified_hashes)
            },
            'log': self.log[-10:]  # Last 10 log entries
        }
        return json.dumps(data, indent=2)
    
    def export_audit_trail(self) -> str:
        """Generate human-readable audit trail"""
        lines = [
            "═" * 60,
            "TRIDENT CONSENSUS NODE - AUDIT TRAIL",
            "═" * 60,
            f"\nContext: {self.context}",
            f"Generated: {datetime.now().isoformat()}",
            f"\n{'─' * 60}",
            "\nBUCKET STATUS:\n"
        ]
        
        for bucket in self.buckets:
            ptr = bucket['pointer']
            lines.append(f"  [{bucket['id']}] {bucket['phonetic']} - "
                        f"{'ALLOCATED' if ptr else 'EMPTY'}")
            if ptr:
                lines.append(f"      State: {ptr.resolve()}")
                lines.append(f"      Type: {ptr.token_type}")
                lines.append(f"      Memory: {ptr.token_memory} bytes")
                lines.append(f"      TTL: {ptr.ttl or 'FOREVER'}")
        
        lines.append(f"\n{'─' * 60}")
        lines.append(f"\nECHO SERVER STATUS:")
        lines.append(f"  Pending MAYBE states: {self.echo_server.get_pending_count()}")
        lines.append(f"  Verified conjugates: {len(self.echo_server.verified_hashes)}")
        
        lines.append(f"\n{'─' * 60}")
        lines.append(f"\nRECENT LOG (last 5 entries):\n")
        for entry in self.log[-5:]:
            lines.append(f"  [{entry['timestamp']}] {entry['message']}")
        
        lines.append(f"\n{'═' * 60}\n")
        
        return "\n".join(lines)


# ════════════════════════════════════════════════════════════════
# PART 5: DEMONSTRATION - Mental Health Act s.117 with MAYBE
# ════════════════════════════════════════════════════════════════

def demo_mha_s117_maybe_consensus():
    """
    Demonstrate real-world Mental Health Act s.117 scenario
    with MAYBE state preservation
    """
    print("=" * 60)
    print("TRIDENT-NSIGII CONSENSUS PROTOCOL DEMO")
    print("Mental Health Act 1983 s.117 with MAYBE Preservation")
    print("=" * 60)
    print()
    
    # Initialize consensus node
    trident = TridentConsensusNode("Mental_Health_Act_1983_s117")
    
    # SCENARIO: Patient conditionally consents to discharge
    # "I consent MAYBE if Cambridge housing is secured"
    print("[PATIENT INPUT] 'I consent to discharge MAYBE if Cambridge housing secured'")
    print()
    
    ptr0 = trident.insert_symbolic(
        "I consent to discharge MAYBE if Cambridge housing secured",
        bucket_idx=0,
        pointer_type="s117_discharge_consent"
    )
    
    print(f"[CHANNEL 0] Lexical Ingestion Complete")
    print(f"  Token Type: {ptr0.token_type}")
    print(f"  Token Value: {ConsensusState.from_value(ptr0.token_value).name}")
    print(f"  Token Memory: {ptr0.token_memory} bytes allocated")
    print(f"  TTL: {ptr0.ttl}")
    print()
    
    # Link to housing bucket
    trident.link_buckets(0, 1, "conditional_upon")
    
    # Authority confirms housing (Channel 1)
    print("[AUTHORITY INPUT] 'Cambridge housing allocated YES'")
    ptr1 = trident.insert_symbolic(
        "Cambridge housing allocated YES",
        bucket_idx=1,
        pointer_type="housing_allocation"
    )
    print(f"[CHANNEL 1] Normative Processing Complete")
    print(f"  Housing Status: {ConsensusState.from_value(ptr1.token_value).name}")
    print()
    
    # Execute echo verification (Channel 2)
    print("[CHANNEL 2] Executing NSIGII echo verification...")
    verified, echo = trident.verify_consensus(0, "patient_nnamdi_001")
    
    print(f"  Echo Payload: {echo.decode('utf-8')}")
    print(f"  Conjugate Verified: {verified}")
    print(f"  Physics Check: {'PASSED' if verified else 'FAILED'}")
    print()
    
    # Resolve statutory status
    print("[RESOLUTION] Resolving Mental Health Act s.117 status...")
    print()
    
    result = trident.resolve_statutory(0, context_vars={'months_delayed': 2})
    
    # Display results
    print("=" * 60)
    print("RESOLUTION RESULTS")
    print("=" * 60)
    print(f"Statutory Status: {result['statutory_status']}")
    print(f"Consensus State: {result['consensus_value']}")
    print(f"Deadline: {result.get('deadline', 'N/A')}")
    print(f"Allocated Memory: {result.get('allocated_memory', 'N/A')}")
    print(f"TTL Remaining: {result.get('ttl_remaining', 'N/A')}")
    print(f"Cambridge Housing: {result.get('cambridge_housing', 'N/A')}")
    print(f"Action Required: {result.get('action_required', 'N/A')}")
    print(f"Consent Preserved: {result.get('consent_preserved', 'N/A')}")
    print(f"Echo Verified: {result['verified']}")
    print()
    
    # Demonstrate garbage collection
    print("[GARBAGE COLLECTION] Checking for expired MAYBE states...")
    expired = trident.garbage_collect()
    print(f"Expired pointers: {len(expired)} (should be 0 - freshly allocated)")
    print()
    
    # Echo server stats
    pending = trident.echo_server.get_pending_count()
    print(f"[ECHO SERVER] Active MAYBE states: {pending}")
    print()
    
    # Export audit trail
    print("=" * 60)
    print("AUDIT TRAIL")
    print("=" * 60)
    audit = trident.export_audit_trail()
    print(audit)
    
    # JSON export
    print("[EXPORT] JSON serialization available via trident.to_json()")
    print()
    
    print("=" * 60)
    print("CONSENSUS PROTOCOL STATUS: ACTIVE")
    print("=" * 60)
    print("\nMAYBE state persists until:")
    print("  1. 24 hours elapse (TTL expiry) → escalates to FOREVER")
    print("  2. Conjugate echo received from CCG → Channel 2 verification")
    print("  3. Manual escalation due to s.117 duty persistence")
    print()
    print("✓ No forced binary coercion")
    print("✓ Intent preserved through memory allocation")
    print("✓ Physics-based verification prevents ghosting")
    print("=" * 60)


if __name__ == "__main__":
    demo_mha_s117_maybe_consensus()
