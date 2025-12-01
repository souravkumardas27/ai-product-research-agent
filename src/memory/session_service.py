"""
Session Service for managing multi-user sessions.
Implements InMemorySessionService with session state management.
"""

import json
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import uuid

from ..config import settings, get_logger

logger = get_logger(__name__)


@dataclass
class Session:
    """User session data."""
    session_id: str
    created_at: datetime
    last_accessed: datetime
    user_id: Optional[str] = None
    state: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class InMemorySessionService:
    """
    In-memory session management service.
    Handles session creation, retrieval, and cleanup.
    """
    
    def __init__(self, session_timeout_minutes: int = 60):
        """
        Initialize session service.
        
        Args:
            session_timeout_minutes: Session timeout in minutes
        """
        self.sessions: Dict[str, Session] = {}
        self.session_timeout = timedelta(minutes=session_timeout_minutes)
        
        logger.info(
            f"Session service initialized",
            timeout_minutes=session_timeout_minutes
        )
    
    def create_session(
        self,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create a new session.
        
        Args:
            user_id: Optional user identifier
            metadata: Optional session metadata
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        session = Session(
            session_id=session_id,
            created_at=now,
            last_accessed=now,
            user_id=user_id,
            metadata=metadata or {}
        )
        
        self.sessions[session_id] = session
        
        logger.info(
            f"Session created",
            session_id=session_id,
            user_id=user_id
        )
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """
        Get session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session object or None if not found/expired
        """
        session = self.sessions.get(session_id)
        
        if not session:
            logger.warning(f"Session not found", session_id=session_id)
            return None
        
        # Check if session expired
        if self._is_expired(session):
            logger.info(f"Session expired", session_id=session_id)
            self.delete_session(session_id)
            return None
        
        # Update last accessed time
        session.last_accessed = datetime.now()
        
        return session
    
    def update_session_state(
        self,
        session_id: str,
        state_updates: Dict[str, Any]
    ) -> bool:
        """
        Update session state.
        
        Args:
            session_id: Session identifier
            state_updates: State updates to apply
            
        Returns:
            True if successful, False otherwise
        """
        session = self.get_session(session_id)
        
        if not session:
            return False
        
        session.state.update(state_updates)
        session.last_accessed = datetime.now()
        
        logger.info(
            f"Session state updated",
            session_id=session_id,
            updates=list(state_updates.keys())
        )
        
        return True
    
    def get_session_state(
        self,
        session_id: str,
        key: Optional[str] = None
    ) -> Optional[Any]:
        """
        Get session state.
        
        Args:
            session_id: Session identifier
            key: Optional specific state key to retrieve
            
        Returns:
            State value or entire state dict
        """
        session = self.get_session(session_id)
        
        if not session:
            return None
        
        if key:
            return session.state.get(key)
        
        return session.state
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted, False if not found
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Session deleted", session_id=session_id)
            return True
        
        return False
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions.
        
        Returns:
            Number of sessions cleaned up
        """
        expired_ids = [
            sid for sid, session in self.sessions.items()
            if self._is_expired(session)
        ]
        
        for sid in expired_ids:
            del self.sessions[sid]
        
        if expired_ids:
            logger.info(f"Cleaned up expired sessions", count=len(expired_ids))
        
        return len(expired_ids)
    
    def _is_expired(self, session: Session) -> bool:
        """Check if session is expired."""
        return datetime.now() - session.last_accessed > self.session_timeout
    
    def get_active_sessions_count(self) -> int:
        """Get count of active (non-expired) sessions."""
        self.cleanup_expired_sessions()
        return len(self.sessions)
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session information.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session info dictionary
        """
        session = self.get_session(session_id)
        
        if not session:
            return None
        
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "last_accessed": session.last_accessed.isoformat(),
            "age_minutes": (datetime.now() - session.created_at).total_seconds() / 60,
            "metadata": session.metadata,
            "state_keys": list(session.state.keys())
        }
    
    def list_sessions(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all active sessions.
        
        Args:
            user_id: Optional filter by user ID
            
        Returns:
            List of session info dictionaries
        """
        self.cleanup_expired_sessions()
        
        sessions = self.sessions.values()
        
        if user_id:
            sessions = [s for s in sessions if s.user_id == user_id]
        
        return [
            {
                "session_id": s.session_id,
                "user_id": s.user_id,
                "created_at": s.created_at.isoformat(),
                "last_accessed": s.last_accessed.isoformat()
            }
            for s in sessions
        ]


# Create global session service instance
session_service = InMemorySessionService()
