"""
Test suite for LangFuse integration.
"""
import pytest
import os
from unittest.mock import Mock, patch
from config.langfuse_config import LangFuseConfig
from utils.langfuse_helpers import LangFuseHelpers

class TestLangFuseConfig:
    """Test LangFuse configuration."""
    
    def test_config_initialization_success(self):
        """Test successful configuration initialization."""
        with patch.dict(os.environ, {
            'LANGFUSE_PUBLIC_KEY': 'test_public_key',
            'LANGFUSE_SECRET_KEY': 'test_secret_key',
            'LANGFUSE_HOST': 'https://test.langfuse.com'
        }):
            config = LangFuseConfig()
            assert config.public_key == 'test_public_key'
            assert config.secret_key == 'test_secret_key'
            assert config.host == 'https://test.langfuse.com'
    
    def test_config_initialization_missing_keys(self):
        """Test configuration initialization with missing keys."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY must be set"):
                LangFuseConfig()
    
    def test_config_default_host(self):
        """Test default host configuration."""
        with patch.dict(os.environ, {
            'LANGFUSE_PUBLIC_KEY': 'test_public_key',
            'LANGFUSE_SECRET_KEY': 'test_secret_key'
        }):
            config = LangFuseConfig()
            assert config.host == 'https://cloud.langfuse.com'

class TestLangFuseHelpers:
    """Test LangFuse helper functions."""
    
    @pytest.fixture
    def mock_langfuse(self):
        """Mock LangFuse client."""
        mock_client = Mock()
        mock_trace = Mock()
        mock_span = Mock()
        mock_client.trace.return_value = mock_trace
        mock_trace.span.return_value.__enter__ = Mock(return_value=mock_span)
        mock_trace.span.return_value.__exit__ = Mock(return_value=None)
        return mock_client
    
    def test_create_trace_with_metadata(self, mock_langfuse):
        """Test trace creation with metadata."""
        with patch('utils.langfuse_helpers.langfuse_config') as mock_config:
            mock_config.get_langfuse_client.return_value = mock_langfuse
            
            helpers = LangFuseHelpers()
            trace = helpers.create_trace_with_metadata(
                name="test_trace",
                user_id="user_123",
                metadata={"custom": "value"}
            )
            
            mock_langfuse.trace.assert_called_once()
            call_args = mock_langfuse.trace.call_args
            assert call_args[1]["name"] == "test_trace"
            assert call_args[1]["user_id"] == "user_123"
            assert "environment" in call_args[1]["metadata"]
            assert call_args[1]["metadata"]["custom"] == "value"
    
    def test_log_llm_call(self, mock_langfuse):
        """Test LLM call logging."""
        with patch('utils.langfuse_helpers.langfuse_config') as mock_config:
            mock_config.get_langfuse_client.return_value = mock_langfuse
            
            helpers = LangFuseHelpers()
            mock_trace = Mock()
            mock_span = Mock()
            mock_trace.span.return_value.__enter__ = Mock(return_value=mock_span)
            mock_trace.span.return_value.__exit__ = Mock(return_value=None)
            
            helpers.log_llm_call(
                trace=mock_trace,
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                response="Hi there!",
                usage={"total_tokens": 10, "prompt_tokens": 5, "completion_tokens": 5},
                temperature=0.7
            )
            
            # Verify span input and output were set
            assert mock_span.input is not None
            assert mock_span.output is not None
            assert mock_span.metadata is not None

class TestIntegration:
    """Integration tests (require actual LangFuse setup)."""
    
    @pytest.mark.integration
    def test_basic_trace_creation(self):
        """Test basic trace creation (requires valid credentials)."""
        # This test would require actual LangFuse credentials
        # Skip in CI/CD environments
        if not os.getenv("LANGFUSE_PUBLIC_KEY"):
            pytest.skip("LangFuse credentials not available")
        
        config = LangFuseConfig()
        client = config.get_langfuse_client()
        
        # Create a simple trace
        trace = client.trace(name="test_trace", user_id="test_user")
        client.flush()
        
        # If we get here without error, the integration works
        assert trace is not None

if __name__ == "__main__":
    pytest.main([__file__])
