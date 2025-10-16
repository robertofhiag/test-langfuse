# LangFuse Observability Project

A comprehensive project structure for implementing LangFuse observability and tracing in your applications. This project provides a solid foundation for tracking, monitoring, and analyzing your LLM applications with LangFuse.

## 🚀 Features

- **Complete LangFuse Integration**: Ready-to-use configuration and helpers
- **Multiple Usage Examples**: Basic and advanced tracing scenarios
- **Error Handling**: Robust error tracking and logging
- **Batch Processing**: Support for batch operations tracing
- **Session Management**: User session and conversation tracking
- **Testing Suite**: Comprehensive tests for all components
- **Helper Utilities**: Reusable functions for common operations

## 📁 Project Structure

```
test-langfuse/
├── config/
│   └── langfuse_config.py      # LangFuse configuration and client setup
├── examples/
│   ├── basic_usage.py          # Basic tracing examples
│   └── advanced_usage.py       # Advanced tracing scenarios
├── utils/
│   └── langfuse_helpers.py     # Helper utilities for common operations
├── tests/
│   └── test_langfuse_integration.py  # Test suite
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🛠️ Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the example environment file and configure your LangFuse credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

```env
# LangFuse Configuration
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key_here
LANGFUSE_SECRET_KEY=your_langfuse_secret_key_here
LANGFUSE_HOST=https://cloud.langfuse.com

# OpenAI Configuration (if using OpenAI)
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Get LangFuse Credentials

1. Sign up at [LangFuse Cloud](https://cloud.langfuse.com) or set up a self-hosted instance
2. Create a new project
3. Go to Settings → API Keys
4. Copy your Public Key and Secret Key

## 🎯 Quick Start

### Basic Usage

```python
from config.langfuse_config import langfuse_config
from openai import OpenAI

# Initialize clients
langfuse = langfuse_config.get_langfuse_client()
openai_client = OpenAI()

# Create a trace
trace = langfuse.trace(
    name="my_first_trace",
    user_id="user_123"
)

# Track an operation
with trace.span(name="openai_call") as span:
    span.input = {"messages": [{"role": "user", "content": "Hello!"}]}
    
    response = openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello!"}]
    )
    
    span.output = {"response": response.choices[0].message.content}

# Send to LangFuse
langfuse.flush()
```

### Using Helper Utilities

```python
from utils.langfuse_helpers import langfuse_helpers

# Create a trace with metadata
trace = langfuse_helpers.create_trace_with_metadata(
    name="workflow_trace",
    user_id="user_123",
    metadata={"workflow_type": "rag_pipeline"}
)

# Log an LLM call
langfuse_helpers.log_llm_call(
    trace=trace,
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Hello!"}],
    response="Hi there!",
    usage={"total_tokens": 10, "prompt_tokens": 5, "completion_tokens": 5}
)

# Flush all traces
langfuse_helpers.flush_all()
```

## 📚 Examples

### Run Basic Examples

```bash
python examples/basic_usage.py
```

This will demonstrate:
- Basic trace creation
- Generation tracking
- Event logging

### Run Advanced Examples

```bash
python examples/advanced_usage.py
```

This will demonstrate:
- Multi-step workflows
- Batch processing
- Error handling and recovery

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=config --cov=utils
```

## 🔧 Configuration Options

### LangFuse Host Configuration

For self-hosted LangFuse instances:

```env
LANGFUSE_HOST=http://localhost:3000
```

### Custom Metadata

Add custom metadata to all traces:

```python
from config.langfuse_config import langfuse_config

# Custom configuration
langfuse_config.metadata = {
    "service": "my-llm-service",
    "version": "1.0.0",
    "environment": "production"
}
```

## 📊 Monitoring and Analytics

Once your traces are being sent to LangFuse, you can:

1. **View Traces**: See all your application traces in the LangFuse dashboard
2. **Analyze Performance**: Track latency, token usage, and costs
3. **Debug Issues**: Identify errors and performance bottlenecks
4. **User Analytics**: Understand user behavior and patterns
5. **A/B Testing**: Compare different models and configurations

## 🚨 Error Handling

The project includes comprehensive error handling:

```python
try:
    # Your LLM operations
    result = process_with_llm(input_data)
except Exception as e:
    # Log error to LangFuse
    langfuse_helpers.log_error(
        trace_id=trace.id,
        error=str(e),
        user_id="user_123"
    )
    raise
```

## 🔄 Best Practices

1. **Always Flush**: Call `langfuse.flush()` after creating traces
2. **Use Spans**: Break down complex operations into spans
3. **Add Metadata**: Include relevant context in metadata
4. **Handle Errors**: Log errors and exceptions properly
5. **User Tracking**: Always include user_id for user analytics
6. **Performance**: Use batch operations for multiple requests

## 📈 Advanced Features

### Session Management

```python
# Create a session trace
session_trace = langfuse_helpers.create_session_trace(
    session_id="session_123",
    user_id="user_123"
)

# Log conversation turns
langfuse_helpers.log_conversation_turn(
    trace=session_trace,
    user_message="Hello!",
    assistant_response="Hi there!",
    turn_number=1,
    model="gpt-3.5-turbo",
    usage={"total_tokens": 10}
)
```

### User Feedback

```python
# Log user feedback
langfuse_helpers.log_user_feedback(
    trace_id="trace_123",
    feedback_type="rating",
    rating=5,
    comment="Great response!",
    user_id="user_123"
)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: [LangFuse Docs](https://langfuse.com/docs)
- **Community**: [LangFuse Discord](https://discord.gg/langfuse)
- **Issues**: Create an issue in this repository

## 🔗 Useful Links

- [LangFuse Website](https://langfuse.com)
- [LangFuse GitHub](https://github.com/langfuse/langfuse)
- [OpenAI API Documentation](https://platform.openai.com/docs)

---

**Happy Tracing! 🎉**

Start building observable LLM applications with confidence using LangFuse.
