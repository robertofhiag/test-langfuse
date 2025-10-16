"""
Basic LangFuse usage example for tracing and observability.
"""
import asyncio
from openai import OpenAI
from config.langfuse_config import langfuse_config

# Initialize clients
langfuse = langfuse_config.get_langfuse_client()
openai_client = OpenAI()

def basic_trace_example():
    """Example of basic tracing with LangFuse."""
    
    # Create a trace
    trace = langfuse.trace(
        name="basic_example",
        user_id="user_123",
        metadata={"environment": "development"}
    )
    
    # Create a span for a specific operation
    with trace.span(name="openai_chat_completion") as span:
        # Add input to the span
        span.input = {"messages": [{"role": "user", "content": "Hello, world!"}]}
        
        # Make API call
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello, world!"}],
            temperature=0.7
        )
        
        # Add output to the span
        span.output = {
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": response.usage.dict()
        }
        
        # Add metadata
        span.metadata = {
            "model": response.model,
            "temperature": 0.7,
            "tokens_used": response.usage.total_tokens
        }
    
    # Flush the trace to LangFuse
    langfuse.flush()
    
    print("Trace sent to LangFuse successfully!")
    return response.choices[0].message.content

def generation_example():
    """Example using LangFuse generation tracking."""
    
    # Create a generation
    generation = langfuse.generation(
        name="chat_generation",
        model="gpt-3.5-turbo",
        input=[{"role": "user", "content": "Explain quantum computing"}],
        metadata={"temperature": 0.7}
    )
    
    # Make API call
    response = openai_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Explain quantum computing"}],
        temperature=0.7
    )
    
    # Update generation with output
    generation.end(
        output=response.choices[0].message.content,
        usage=response.usage.dict()
    )
    
    # Flush to LangFuse
    langfuse.flush()
    
    print("Generation tracked in LangFuse successfully!")
    return response.choices[0].message.content

def event_tracking_example():
    """Example of event tracking."""
    
    # Track an event
    langfuse.event(
        name="user_action",
        user_id="user_123",
        input={"action": "button_click", "button": "submit"},
        output={"status": "success"},
        metadata={"page": "home", "timestamp": "2024-01-01T12:00:00Z"}
    )
    
    # Flush to LangFuse
    langfuse.flush()
    
    print("Event tracked in LangFuse successfully!")

if __name__ == "__main__":
    print("Running LangFuse examples...")
    
    # Run examples
    try:
        print("\n1. Basic Trace Example:")
        result1 = basic_trace_example()
        print(f"Response: {result1}")
        
        print("\n2. Generation Example:")
        result2 = generation_example()
        print(f"Response: {result2}")
        
        print("\n3. Event Tracking Example:")
        event_tracking_example()
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure to set up your environment variables in .env file")
