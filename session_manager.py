from datetime import datetime
from typing import Dict, List, Optional
from config import Config

class SessionManager:
    """Manages call sessions and transcriptions"""
    
    def __init__(self):
        # Store active conversation sessions
        self._sessions: Dict[str, List[dict]] = {}
        
        # Store transcriptions for all calls
        self._transcriptions: Dict[str, List[dict]] = {}
        
        # Store Azure AI Foundry Agent threads per call
        self._agent_threads: Dict[str, str] = {}
        
        # Store last processed message IDs to avoid duplicates
        self._last_message_ids: Dict[str, str] = {}
    
    def create_session(self, call_sid: str) -> None:
        """
        Create a new session for a call
        
        Args:
            call_sid: Unique identifier for the call
        """
        # Initialize conversation with system prompt
        self._sessions[call_sid] = [
            {"role": "system", "content": Config.SYSTEM_PROMPT}
        ]
        
        # Initialize transcription storage
        self._transcriptions[call_sid] = []
        
        print(f"Session created for call: {call_sid}")
    
    def add_user_message(self, call_sid: str, message: str) -> None:
        """
        Add a user message to the session and transcription
        
        Args:
            call_sid: Call identifier
            message: User's message
        """
        if call_sid not in self._sessions:
            self.create_session(call_sid)
        
        # Add to conversation
        self._sessions[call_sid].append({"role": "user", "content": message})
        
        # Add to transcription
        self._transcriptions[call_sid].append({
            "timestamp": datetime.now().isoformat(),
            "speaker": "user",
            "text": message
        })
    
    def add_assistant_message(self, call_sid: str, message: str) -> None:
        """
        Add an assistant message to the session and transcription
        
        Args:
            call_sid: Call identifier
            message: Assistant's message
        """
        if call_sid not in self._sessions:
            self.create_session(call_sid)
        
        # Add to conversation
        self._sessions[call_sid].append({"role": "assistant", "content": message})
        
        # Add to transcription
        self._transcriptions[call_sid].append({
            "timestamp": datetime.now().isoformat(),
            "speaker": "assistant",
            "text": message
        })
    
    def get_conversation(self, call_sid: str) -> List[dict]:
        """
        Get the conversation history for a call (optimized for speed)
        
        Args:
            call_sid: Call identifier
            
        Returns:
            List of conversation messages (limited to recent history for faster processing)
        """
        full_conversation = self._sessions.get(call_sid, [])
        
        # Keep system prompt + last 6 messages (3 exchanges) for speed
        if len(full_conversation) <= 7:  # system + 6 messages
            return full_conversation
        
        # Always include system prompt + recent 6 messages
        return [full_conversation[0]] + full_conversation[-6:]
    
    def get_transcription(self, call_sid: str) -> Optional[dict]:
        """
        Get the transcription data for a call
        
        Args:
            call_sid: Call identifier
            
        Returns:
            Dictionary with transcription data or None if not found
        """
        if call_sid not in self._transcriptions:
            return None
        
        transcriptions = self._transcriptions[call_sid]
        return {
            "call_sid": call_sid,
            "transcriptions": transcriptions,
            "total_messages": len(transcriptions),
            "is_active": call_sid in self._sessions
        }
    
    def get_active_calls(self) -> dict:
        """
        Get information about active and completed calls
        
        Returns:
            Dictionary with active calls, completed calls, and totals
        """
        active_calls = list(self._sessions.keys())
        all_calls = list(self._transcriptions.keys())
        completed_calls = [call for call in all_calls if call not in active_calls]
        
        return {
            "active_calls": active_calls,
            "completed_calls": completed_calls[-10:],  # Last 10 completed calls
            "total_calls": len(all_calls)
        }
    
    def end_session(self, call_sid: str) -> None:
        """
        End a session (remove from active sessions but keep transcription)
        
        Args:
            call_sid: Call identifier
        """
        if call_sid in self._sessions:
            del self._sessions[call_sid]
            print(f"Session ended for call: {call_sid}. Transcription preserved.")
    
    def session_exists(self, call_sid: str) -> bool:
        """
        Check if a session exists
        
        Args:
            call_sid: Call identifier
            
        Returns:
            True if session exists, False otherwise
        """
        return call_sid in self._sessions
    
    def set_agent_thread(self, call_sid: str, thread_id: str) -> None:
        """
        Store the Azure AI Foundry Agent thread ID for a call
        
        Args:
            call_sid: Call identifier
            thread_id: Azure AI Foundry Agent thread ID
        """
        self._agent_threads[call_sid] = thread_id
        print(f"Agent thread {thread_id} linked to call: {call_sid}")
    
    def get_agent_thread(self, call_sid: str) -> Optional[str]:
        """
        Get the Azure AI Foundry Agent thread ID for a call
        
        Args:
            call_sid: Call identifier
            
        Returns:
            Thread ID if exists, None otherwise
        """
        return self._agent_threads.get(call_sid)
    
    def set_last_message_id(self, call_sid: str, message_id: str) -> None:
        """
        Store the last processed message ID for a call
        
        Args:
            call_sid: Call identifier
            message_id: Last processed message ID
        """
        self._last_message_ids[call_sid] = message_id
    
    def get_last_message_id(self, call_sid: str) -> Optional[str]:
        """
        Get the last processed message ID for a call
        
        Args:
            call_sid: Call identifier
            
        Returns:
            Last message ID if exists, None otherwise
        """
        return self._last_message_ids.get(call_sid)
    
    def end_session(self, call_sid: str) -> None:
        """
        End a session (remove from active sessions but keep transcription)
        
        Args:
            call_sid: Call identifier
        """
        if call_sid in self._sessions:
            del self._sessions[call_sid]
        
        # Clean up agent thread reference
        if call_sid in self._agent_threads:
            del self._agent_threads[call_sid]
        
        # Clean up last message ID tracking
        if call_sid in self._last_message_ids:
            del self._last_message_ids[call_sid]
            
        print(f"Session ended for call: {call_sid}. Transcription preserved.")