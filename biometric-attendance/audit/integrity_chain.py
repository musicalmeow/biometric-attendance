import hashlib
import json
from typing import List, Dict, Any


class IntegrityChain:
    """Tamper-evident audit log integrity verification."""
    
    @staticmethod
    def generate_hash(previous_hash: str, log_payload: Dict[str, Any]) -> str:
        """
        Generate hash for integrity chain linking.
        
        Args:
            previous_hash: Hash of previous log entry
            log_payload: Current log data dictionary
        
        Returns:
            SHA-256 hash of previous_hash + current_log_data
        """
        # Convert payload to sorted JSON for consistent hashing
        payload_json = json.dumps(log_payload, sort_keys=True, separators=(',', ':'))
        
        # Combine previous hash with current payload
        combined_data = previous_hash + payload_json
        
        # Generate SHA-256 hash
        return hashlib.sha256(combined_data.encode('utf-8')).hexdigest()
    
    @staticmethod
    def verify_chain(logs: List[Dict[str, Any]]) -> bool:
        """
        Verify integrity of audit log chain.
        
        Args:
            logs: List of audit log dictionaries with hash field
        
        Returns:
            True if chain integrity is valid, False otherwise
        """
        if not logs:
            return True
        
        # Verify each link in the chain
        for i in range(len(logs)):
            current_log = logs[i]
            
            # Skip first log (no previous hash to verify)
            if i == 0:
                expected_hash = IntegrityChain.generate_hash("", current_log)
            else:
                previous_log = logs[i - 1]
                previous_hash = previous_log.get('integrity_hash', '')
                expected_hash = IntegrityChain.generate_hash(previous_hash, current_log)
            
            actual_hash = current_log.get('integrity_hash', '')
            
            if actual_hash != expected_hash:
                return False
        
        return True
    
    @staticmethod
    def create_log_entry(
        log_data: Dict[str, Any], 
        previous_hash: str = ""
    ) -> Dict[str, Any]:
        """
        Create log entry with integrity hash.
        
        Args:
            log_data: Log data dictionary
            previous_hash: Hash of previous log entry
        
        Returns:
            Log entry dictionary with integrity hash
        """
        # Create copy of log data
        log_entry = log_data.copy()
        
        # Generate and add integrity hash
        integrity_hash = IntegrityChain.generate_hash(previous_hash, log_data)
        log_entry['integrity_hash'] = integrity_hash
        
        return log_entry
    
    @staticmethod
    def extract_log_data(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract original log data without integrity hash.
        
        Args:
            log_entry: Log entry with integrity hash
        
        Returns:
            Original log data without integrity hash
        """
        log_data = log_entry.copy()
        log_data.pop('integrity_hash', None)
        return log_data
    
    @staticmethod
    def get_chain_summary(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of chain integrity verification.
        
        Args:
            logs: List of audit log dictionaries
        
        Returns:
            Dictionary with verification summary
        """
        if not logs:
            return {
                'total_logs': 0,
                'valid_chain': True,
                'first_log_hash': None,
                'last_log_hash': None
            }
        
        is_valid = IntegrityChain.verify_chain(logs)
        
        return {
            'total_logs': len(logs),
            'valid_chain': is_valid,
            'first_log_hash': logs[0].get('integrity_hash'),
            'last_log_hash': logs[-1].get('integrity_hash'),
            'chain_broken_at': None if is_valid else IntegrityChain._find_break_point(logs)
        }
    
    @staticmethod
    def _find_break_point(logs: List[Dict[str, Any]]) -> int:
        """
        Find the index where chain integrity breaks.
        
        Args:
            logs: List of audit log dictionaries
        
        Returns:
            Index of break point, or -1 if no break
        """
        for i in range(1, len(logs)):
            previous_log = logs[i - 1]
            current_log = logs[i]
            
            previous_hash = previous_log.get('integrity_hash', '')
            expected_hash = IntegrityChain.generate_hash(previous_hash, current_log)
            actual_hash = current_log.get('integrity_hash', '')
            
            if actual_hash != expected_hash:
                return i
        
        return -1
