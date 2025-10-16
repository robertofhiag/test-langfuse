"""
Helper utilities for LangFuse integration.
"""
from typing import Dict, Any, Optional, List
from langfuse import Langfuse
from config.langfuse_config import langfuse_config

class LangFuseHelpers:
    """Helper class for common LangFuse operations."""
    
    def __init__(self):
        self.langfuse = langfuse_config.get_langfuse_client()
    
    def create_trace_with_metadata(
        self, 
        name: str, 
        user_id: str, 
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Create a trace with standardized metadata."""
        default_metadata = {
            "environment": "production",
            "version": "1.0.0",
            "timestamp": self._get_timestamp()
        }
        
        if metadata:
            default_metadata.update(metadata)
        
        return self.langfuse.trace(
            name=name,
            user_id=user_id,
            metadata=default_metadata
        )
    
    def log_llm_call(
        self,
        trace,
        model: str,
        messages: List[Dict[str, str]],
        response: str,
        usage: Dict[str, int],
        temperature: float = 0.7,
        **kwargs
    ):
        """Log an LLM call with standardized format."""
        with trace.span(name="llm_call") as span:
            span.input = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                **kwargs
            }
            
            span.output = {
                "content": response,
                "model": model,
                "usage": usage
            }
            
            span.metadata = {
                "model": model,
                "temperature": temperature,
                "tokens_used": usage.get("total_tokens", 0),
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0)
            }
    
    def log_retrieval_operation(
        self,
        trace,
        query: str,
        retrieved_docs: List[Dict[str, Any]],
        retrieval_method: str = "semantic_search"
    ):
        """Log a retrieval operation."""
        with trace.span(name="retrieval") as span:
            span.input = {
                "query": query,
                "retrieval_method": retrieval_method
            }
            
            span.output = {
                "retrieved_documents": retrieved_docs,
                "num_documents": len(retrieved_docs)
            }
            
            span.metadata = {
                "retrieval_method": retrieval_method,
                "num_documents": len(retrieved_docs),
                "avg_score": sum(doc.get("score", 0) for doc in retrieved_docs) / len(retrieved_docs) if retrieved_docs else 0
            }
    
    def log_user_feedback(
        self,
        trace_id: str,
        feedback_type: str,
        rating: Optional[int] = None,
        comment: Optional[str] = None,
        user_id: Optional[str] = None
    ):
        """Log user feedback for a trace."""
        self.langfuse.score(
            trace_id=trace_id,
            name=feedback_type,
            value=rating,
            comment=comment,
            user_id=user_id
        )
    
    def create_session_trace(
        self,
        session_id: str,
        user_id: str,
        session_metadata: Optional[Dict[str, Any]] = None
    ):
        """Create a trace for a user session."""
        metadata = {
            "session_id": session_id,
            "session_type": "conversation"
        }
        
        if session_metadata:
            metadata.update(session_metadata)
        
        return self.create_trace_with_metadata(
            name=f"session_{session_id}",
            user_id=user_id,
            metadata=metadata
        )
    
    def log_conversation_turn(
        self,
        trace,
        user_message: str,
        assistant_response: str,
        turn_number: int,
        model: str,
        usage: Dict[str, int]
    ):
        """Log a conversation turn."""
        with trace.span(name=f"conversation_turn_{turn_number}") as span:
            span.input = {
                "user_message": user_message,
                "turn_number": turn_number
            }
            
            span.output = {
                "assistant_response": assistant_response,
                "model": model,
                "usage": usage
            }
            
            span.metadata = {
                "turn_number": turn_number,
                "model": model,
                "tokens_used": usage.get("total_tokens", 0),
                "message_length": len(user_message),
                "response_length": len(assistant_response)
            }
    
    def get_trace_summary(self, trace_id: str) -> Dict[str, Any]:
        """Get a summary of a trace (requires LangFuse API access)."""
        # This would require additional API calls to LangFuse
        # For now, return a placeholder
        return {
            "trace_id": trace_id,
            "status": "retrieved",
            "note": "Full trace details available in LangFuse dashboard"
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.utcnow().isoformat() + "Z"
    
    def flush_all(self):
        """Flush all pending traces to LangFuse."""
        self.langfuse.flush()

# Global helper instance
langfuse_helpers = LangFuseHelpers()
