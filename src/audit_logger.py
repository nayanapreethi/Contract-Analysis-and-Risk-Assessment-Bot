"""
Audit Logger Module
Maintains audit trails for all contract analysis activities
"""
import json
import os
import hashlib
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

from config import AUDIT_LOG_FILE, LOGS_DIR


class ActionType(Enum):
    """Types of actions that can be audited"""
    CONTRACT_UPLOAD = "contract_upload"
    CONTRACT_PARSE = "contract_parse"
    CONTRACT_ANALYZE = "contract_analyze"
    RISK_ASSESSMENT = "risk_assessment"
    CLAUSE_EXTRACTION = "clause_extraction"
    LLM_QUERY = "llm_query"
    EXPORT_GENERATE = "export_generate"
    TEMPLATE_GENERATE = "template_generate"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    SETTINGS_CHANGE = "settings_change"
    DATA_EXPORT = "data_export"


@dataclass
class AuditEvent:
    """Represents a single audit event"""
    event_id: str
    timestamp: str
    action: str
    action_type: ActionType
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    contract_id: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    success: bool = True
    error_message: Optional[str] = None
    processing_time_ms: Optional[int] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        data = asdict(self)
        data['action_type'] = self.action_type.value
        return data
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'AuditEvent':
        """Create from dictionary"""
        data['action_type'] = ActionType(data['action_type'])
        return cls(**data)


class AuditLogger:
    """Main audit logging class"""
    
    def __init__(self, log_file: Path = AUDIT_LOG_FILE, 
                 enable_file_logging: bool = True,
                 max_log_entries: int = 10000):
        self.log_file = log_file
        self.enable_file_logging = enable_file_logging
        self.max_log_entries = max_log_entries
        self.events: List[AuditEvent] = []
        
        if enable_file_logging:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            self._load_existing_logs()
    
    def _generate_event_id(self) -> str:
        """Generate unique event ID"""
        timestamp = datetime.now().isoformat()
        random_str = os.urandom(8).hex()
        hash_input = f"{timestamp}{random_str}"
        return hashlib.sha256(hash_input.encode()).hexdigest()[:16]
    
    def _load_existing_logs(self):
        """Load existing logs from file"""
        if self.log_file.exists():
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.events = [AuditEvent.from_dict(e) for e in data]
            except (json.JSONDecodeError, FileNotFoundError):
                self.events = []
    
    def _save_logs(self):
        """Save logs to file"""
        if not self.enable_file_logging:
            return
        
        # Trim if exceeding max entries
        if len(self.events) > self.max_log_entries:
            self.events = self.events[-self.max_log_entries:]
        
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump([e.to_dict() for e in self.events], f, indent=2)
        except Exception:
            pass  # Silently fail on write errors
    
    def log_event(self,
                  action: str,
                  action_type: ActionType,
                  contract_id: Optional[str] = None,
                  user_id: Optional[str] = None,
                  session_id: Optional[str] = None,
                  details: Optional[Dict[str, Any]] = None,
                  ip_address: Optional[str] = None,
                  user_agent: Optional[str] = None,
                  success: bool = True,
                  error_message: Optional[str] = None,
                  processing_time_ms: Optional[int] = None) -> AuditEvent:
        """
        Log a new event
        
        Args:
            action: Human-readable description of the action
            action_type: Type of action from ActionType enum
            contract_id: ID of the contract involved (if applicable)
            user_id: ID of the user (if applicable)
            session_id: Current session ID
            details: Additional details about the event
            ip_address: Client IP address
            user_agent: Client user agent
            success: Whether the action was successful
            error_message: Error message if action failed
            processing_time_ms: Time taken to process the action
        
        Returns:
            The created AuditEvent
        """
        event = AuditEvent(
            event_id=self._generate_event_id(),
            timestamp=datetime.now().isoformat(),
            action=action,
            action_type=action_type,
            user_id=user_id,
            session_id=session_id,
            contract_id=contract_id,
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
            error_message=error_message,
            processing_time_ms=processing_time_ms
        )
        
        self.events.append(event)
        self._save_logs()
        
        return event
    
    def log_contract_upload(self,
                           contract_id: str,
                           filename: str,
                           file_type: str,
                           file_size: int,
                           user_id: Optional[str] = None,
                           session_id: Optional[str] = None) -> AuditEvent:
        """Log contract upload event"""
        return self.log_event(
            action=f"Uploaded contract: {filename}",
            action_type=ActionType.CONTRACT_UPLOAD,
            contract_id=contract_id,
            user_id=user_id,
            session_id=session_id,
            details={
                "filename": filename,
                "file_type": file_type,
                "file_size_bytes": file_size
            }
        )
    
    def log_contract_parse(self,
                          contract_id: str,
                          success: bool,
                          word_count: int = 0,
                          error_message: Optional[str] = None,
                          processing_time_ms: Optional[int] = None) -> AuditEvent:
        """Log contract parse event"""
        return self.log_event(
            action=f"Parsed contract {contract_id}",
            action_type=ActionType.CONTRACT_PARSE,
            contract_id=contract_id,
            success=success,
            error_message=error_message,
            processing_time_ms=processing_time_ms,
            details={
                "word_count": word_count
            }
        )
    
    def log_analysis(self,
                    contract_id: str,
                    analysis_type: str,
                    success: bool,
                    risk_score: Optional[float] = None,
                    error_message: Optional[str] = None,
                    processing_time_ms: Optional[int] = None) -> AuditEvent:
        """Log contract analysis event"""
        return self.log_event(
            action=f"Analyzed contract {contract_id} - {analysis_type}",
            action_type=ActionType.CONTRACT_ANALYZE,
            contract_id=contract_id,
            success=success,
            error_message=error_message,
            processing_time_ms=processing_time_ms,
            details={
                "analysis_type": analysis_type,
                "risk_score": risk_score
            }
        )
    
    def log_risk_assessment(self,
                           contract_id: str,
                           overall_score: float,
                           risk_level: str,
                           high_risk_count: int,
                           medium_risk_count: int) -> AuditEvent:
        """Log risk assessment completion"""
        return self.log_event(
            action=f"Completed risk assessment for {contract_id}",
            action_type=ActionType.RISK_ASSESSMENT,
            contract_id=contract_id,
            details={
                "overall_score": overall_score,
                "risk_level": risk_level,
                "high_risk_count": high_risk_count,
                "medium_risk_count": medium_risk_count
            }
        )
    
    def log_llm_query(self,
                     contract_id: str,
                     query_type: str,
                     tokens_used: int,
                     success: bool,
                     error_message: Optional[str] = None,
                     processing_time_ms: Optional[int] = None) -> AuditEvent:
        """Log LLM query event"""
        return self.log_event(
            action=f"LLM query for {contract_id} - {query_type}",
            action_type=ActionType.LLM_QUERY,
            contract_id=contract_id,
            success=success,
            error_message=error_message,
            processing_time_ms=processing_time_ms,
            details={
                "query_type": query_type,
                "tokens_used": tokens_used
            }
        )
    
    def log_export(self,
                  contract_id: str,
                  export_type: str,
                  filename: str) -> AuditEvent:
        """Log export generation event"""
        return self.log_event(
            action=f"Generated {export_type} export: {filename}",
            action_type=ActionType.EXPORT_GENERATE,
            contract_id=contract_id,
            details={
                "export_type": export_type,
                "filename": filename
            }
        )
    
    def log_template_generation(self,
                               template_name: str,
                               fields_filled: int) -> AuditEvent:
        """Log template generation event"""
        return self.log_event(
            action=f"Generated template: {template_name}",
            action_type=ActionType.TEMPLATE_GENERATE,
            details={
                "template_name": template_name,
                "fields_filled": fields_filled
            }
        )
    
    def get_events(self, 
                   contract_id: Optional[str] = None,
                   action_type: Optional[ActionType] = None,
                   user_id: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None,
                   limit: int = 100) -> List[AuditEvent]:
        """
        Query audit events
        
        Args:
            contract_id: Filter by contract ID
            action_type: Filter by action type
            user_id: Filter by user ID
            start_date: Filter events after this date
            end_date: Filter events before this date
            limit: Maximum events to return
        
        Returns:
            List of matching AuditEvents
        """
        filtered = self.events
        
        if contract_id:
            filtered = [e for e in filtered if e.contract_id == contract_id]
        
        if action_type:
            filtered = [e for e in filtered if e.action_type == action_type]
        
        if user_id:
            filtered = [e for e in filtered if e.user_id == user_id]
        
        if start_date:
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp) >= start_date]
        
        if end_date:
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp) <= end_date]
        
        return filtered[-limit:]
    
    def get_contract_history(self, contract_id: str) -> List[Dict]:
        """Get complete history for a contract"""
        events = self.get_events(contract_id=contract_id, limit=1000)
        
        history = []
        for event in events:
            history.append({
                "timestamp": event.timestamp,
                "action": event.action,
                "type": event.action_type.value,
                "success": event.success,
                "details": event.details
            })
        
        return history
    
    def get_statistics(self, 
                       start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None) -> Dict:
        """Get audit statistics"""
        events = self.events
        
        if start_date:
            events = [e for e in events if datetime.fromisoformat(e.timestamp) >= start_date]
        if end_date:
            events = [e for e in events if datetime.fromisoformat(e.timestamp) <= end_date]
        
        # Count by action type
        action_counts = {}
        for event in events:
            action_type = event.action_type.value
            action_counts[action_type] = action_counts.get(action_type, 0) + 1
        
        # Count successes and failures
        success_count = sum(1 for e in events if e.success)
        failure_count = len(events) - success_count
        
        # Contracts analyzed
        contract_ids = set(e.contract_id for e in events if e.contract_id)
        
        return {
            "total_events": len(events),
            "successful_actions": success_count,
            "failed_actions": failure_count,
            "action_breakdown": action_counts,
            "unique_contracts": len(contract_ids),
            "contracts_analyzed": list(contract_ids)[:20],  # First 20
            "date_range": {
                "start": min(e.timestamp for e in events) if events else None,
                "end": max(e.timestamp for e in events) if events else None
            }
        }
    
    def export_audit_log(self, 
                         format: str = "json",
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> str:
        """Export audit log in specified format"""
        events = self.events
        
        if start_date:
            events = [e for e in events if datetime.fromisoformat(e.timestamp) >= start_date]
        if end_date:
            events = [e for e in events if datetime.fromisoformat(e.timestamp) <= end_date]
        
        if format == "json":
            return json.dumps([e.to_dict() for e in events], indent=2)
        
        elif format == "csv":
            import csv
            import io
            
            output = io.StringIO()
            fieldnames = ["event_id", "timestamp", "action", "action_type", 
                         "contract_id", "success", "error_message"]
            
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in events:
                writer.writerow({
                    "event_id": event.event_id,
                    "timestamp": event.timestamp,
                    "action": event.action,
                    "action_type": event.action_type.value,
                    "contract_id": event.contract_id or "",
                    "success": event.success,
                    "error_message": event.error_message or ""
                })
            
            return output.getvalue()
        
        return ""
    
    def clear_logs(self, before_date: Optional[datetime] = None):
        """Clear audit logs"""
        if before_date:
            self.events = [
                e for e in self.events 
                if datetime.fromisoformat(e.timestamp) >= before_date
            ]
        else:
            self.events = []
        
        self._save_logs()
    
    def create_session(self, user_id: Optional[str] = None,
                       ip_address: Optional[str] = None,
                       user_agent: Optional[str] = None) -> str:
        """Create a new session and return session ID"""
        import uuid
        session_id = str(uuid.uuid4())[:16]
        
        self.log_event(
            action="Session created",
            action_type=ActionType.USER_LOGIN,
            user_id=user_id,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        return session_id
    
    def end_session(self, session_id: str):
        """End a session"""
        self.log_event(
            action="Session ended",
            action_type=ActionType.USER_LOGOUT,
            session_id=session_id
        )


class ConfidentialityManager:
    """Manages data confidentiality for audit logs"""
    
    def __init__(self, logger: AuditLogger):
        self.logger = logger
    
    def sanitize_event(self, event: AuditEvent, 
                       sensitive_fields: List[str] = None) -> AuditEvent:
        """
        Remove or mask sensitive information from an event
        
        Args:
            event: The audit event to sanitize
            sensitive_fields: Fields to mask (ip_address, user_agent, etc.)
        
        Returns:
            Sanitized AuditEvent
        """
        if sensitive_fields is None:
            sensitive_fields = ["ip_address", "user_agent"]
        
        sanitized = AuditEvent(
            event_id=event.event_id,
            timestamp=event.timestamp,
            action=event.action,
            action_type=event.action_type,
            user_id=event.user_id,
            session_id=event.session_id,
            contract_id=event.contract_id,
            details=event.details.copy(),
            success=event.success,
            error_message=event.error_message,
            processing_time_ms=event.processing_time_ms
        )
        
        # Mask IP address
        if "ip_address" in sensitive_fields and sanitized.ip_address:
            sanitized.ip_address = self._mask_ip(sanitized.ip_address)
        
        # Mask user agent
        if "user_agent" in sensitive_fields and sanitized.user_agent:
            sanitized.user_agent = self._mask_user_agent(sanitized.user_agent)
        
        # Mask sensitive details
        sensitive_keys = ["api_key", "password", "token", "secret"]
        for key in sanitized.details:
            if any(sk in key.lower() for sk in sensitive_keys):
                sanitized.details[key] = "***REDACTED***"
        
        return sanitized
    
    def _mask_ip(self, ip: str) -> str:
        """Mask IP address for privacy"""
        parts = ip.split('.')
        if len(parts) == 4:
            return f"{parts[0]}.xxx.xxx.xxx"
        return "xxx.xxx.xxx.xxx"
    
    def _mask_user_agent(self, ua: str) -> str:
        """Simplify user agent for privacy"""
        if "Chrome" in ua:
            return "Chrome Browser"
        elif "Firefox" in ua:
            return "Firefox Browser"
        elif "Safari" in ua:
            return "Safari Browser"
        return "Unknown Browser"


def create_audit_logger() -> AuditLogger:
    """Factory function to create audit logger"""
    return AuditLogger()


def create_audit_logger_with_confidentiality() -> tuple:
    """Factory function to create logger with confidentiality manager"""
    logger = create_audit_logger()
    manager = ConfidentialityManager(logger)
    return logger, manager
