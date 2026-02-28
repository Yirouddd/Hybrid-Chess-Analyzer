"""
Sessions Module
Manages chess sessions
"""

from typing import Dict, Optional
from .models import ChessSession
import time


class SessionManager:
    """Session manager class for handling chess game sessions"""
    
    def __init__(self, session_timeout: int = 3600):
        """
        Initialize session manager
        
        Args:
            session_timeout: Session timeout in seconds (default: 1 hour)
        """
        self._sessions: Dict[str, ChessSession] = {}
        self._session_timeout = session_timeout
        self._last_access: Dict[str, float] = {}
    
    def get_session(self, session_id: str = "default") -> ChessSession:
        """
        Get or create a session
        
        Args:
            session_id: Session ID
        
        Returns:
            Session object
        """
        # Clean expired sessions
        self._clean_expired()
        
        # Get or create session
        if session_id not in self._sessions:
            self._sessions[session_id] = ChessSession(session_id)
        
        # Update access time
        self._last_access[session_id] = time.time()
        
        return self._sessions[session_id]
    
    def clear_session(self, session_id: str):
        """
        Clear a specific session
        
        Args:
            session_id: Session ID
        """
        if session_id in self._sessions:
            del self._sessions[session_id]
        if session_id in self._last_access:
            del self._last_access[session_id]
    
    def clear_all(self):
        """Clear all sessions"""
        self._sessions.clear()
        self._last_access.clear()
    
    def _clean_expired(self):
        """Clean expired sessions"""
        current_time = time.time()
        expired = []
        
        for session_id, last_time in self._last_access.items():
            if current_time - last_time > self._session_timeout:
                expired.append(session_id)
        
        for session_id in expired:
            self.clear_session(session_id)
    
    def get_active_count(self) -> int:
        """Get number of active sessions"""
        self._clean_expired()
        return len(self._sessions)
    
    def get_all_sessions(self) -> Dict[str, Dict]:
        """Get information for all sessions"""
        return {
            sid: session.to_dict() 
            for sid, session in self._sessions.items()
        }


# Global session manager singleton
session_manager = SessionManager()