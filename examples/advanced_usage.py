"""
Advanced LangFuse usage examples with complex tracing scenarios.
"""
import asyncio
from typing import List, Dict, Any
from openai import OpenAI
from config.langfuse_config import langfuse_config

# Initialize clients
langfuse = langfuse_config.get_langfuse_config()
openai_client = OpenAI()

class AdvancedTracing:
    """Advanced tracing examples with LangFuse."""
    
    def __init__(self):
        self.langfuse = langfuse_config.get_langfuse_client()
        self.openai = openai_client
    
    def multi_step_workflow(self, user_query: str) -> Dict[str, Any]:
        """Example of tracing a multi-step workflow."""
        
        # Create main trace
        trace = self.langfuse.trace(
            name="multi_step_workflow",
            user_id="user_123",
            metadata={"workflow_type": "rag_pipeline"}
        )
        
        results = {}
        
        # Step 1: Query preprocessing
        with trace.span(name="query_preprocessing") as span:
            span.input = {"raw_query": user_query}
            
            # Simulate preprocessing
            processed_query = user_query.lower().strip()
            span.output = {"processed_query": processed_query}
            span.metadata = {"step": 1, "operation": "preprocessing"}
            
            results["processed_query"] = processed_query
        
        # Step 2: Document retrieval
        with trace.span(name="document_retrieval") as span:
            span.input = {"query": processed_query}
            
            # Simulate document retrieval
            retrieved_docs = [
                {"id": "doc1", "content": "Sample document 1", "score": 0.95},
                {"id": "doc2", "content": "Sample document 2", "score": 0.87}
            ]
            
            span.output = {"retrieved_documents": retrieved_docs}
            span.metadata = {"step": 2, "operation": "retrieval", "num_docs": len(retrieved_docs)}
            
            results["retrieved_docs"] = retrieved_docs
        
        # Step 3: LLM generation
        with trace.span(name="llm_generation") as span:
            context = " ".join([doc["content"] for doc in retrieved_docs])
            messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": f"Context: {context}\n\nQuery: {processed_query}"}
            ]
            
            span.input = {"messages": messages, "context_length": len(context)}
            
            # Make API call
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7
            )
            
            span.output = {
                "content": response.choices[0].message.content,
                "model": response.model,
                "usage": response.usage.dict()
            }
            span.metadata = {
                "step": 3,
                "operation": "generation",
                "model": response.model,
                "tokens_used": response.usage.total_tokens
            }
            
            results["generated_response"] = response.choices[0].message.content
        
        # Step 4: Response post-processing
        with trace.span(name="response_postprocessing") as span:
            span.input = {"raw_response": results["generated_response"]}
            
            # Simulate post-processing
            final_response = results["generated_response"].strip()
            span.output = {"final_response": final_response}
            span.metadata = {"step": 4, "operation": "postprocessing"}
            
            results["final_response"] = final_response
        
        # Update trace with final results
        trace.update(
            output=results,
            metadata={"total_steps": 4, "status": "completed"}
        )
        
        # Flush to LangFuse
        self.langfuse.flush()
        
        return results
    
    def batch_processing_trace(self, queries: List[str]) -> List[Dict[str, Any]]:
        """Example of tracing batch processing operations."""
        
        # Create main trace for batch processing
        trace = self.langfuse.trace(
            name="batch_processing",
            user_id="user_123",
            metadata={"batch_size": len(queries), "processing_type": "parallel"}
        )
        
        results = []
        
        # Process each query in the batch
        for i, query in enumerate(queries):
            with trace.span(name=f"query_processing_{i}") as span:
                span.input = {"query": query, "batch_index": i}
                
                # Simulate processing
                response = self.openai.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": query}],
                    temperature=0.7
                )
                
                result = {
                    "query": query,
                    "response": response.choices[0].message.content,
                    "tokens_used": response.usage.total_tokens
                }
                
                span.output = result
                span.metadata = {
                    "batch_index": i,
                    "model": response.model,
                    "tokens_used": response.usage.total_tokens
                }
                
                results.append(result)
        
        # Update trace with batch results
        trace.update(
            output={"results": results, "total_processed": len(results)},
            metadata={"status": "completed", "total_tokens": sum(r["tokens_used"] for r in results)}
        )
        
        # Flush to LangFuse
        self.langfuse.flush()
        
        return results
    
    def error_handling_trace(self, query: str) -> Dict[str, Any]:
        """Example of tracing with error handling."""
        
        trace = self.langfuse.trace(
            name="error_handling_example",
            user_id="user_123"
        )
        
        try:
            with trace.span(name="risky_operation") as span:
                span.input = {"query": query}
                
                # Simulate a risky operation that might fail
                if "error" in query.lower():
                    raise ValueError("Simulated error for demonstration")
                
                # Normal processing
                response = self.openai.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": query}],
                    temperature=0.7
                )
                
                span.output = {"response": response.choices[0].message.content}
                span.metadata = {"status": "success"}
                
                return {"status": "success", "response": response.choices[0].message.content}
                
        except Exception as e:
            # Log the error in the trace
            trace.update(
                output={"error": str(e)},
                metadata={"status": "error", "error_type": type(e).__name__}
            )
            
            # Create an error event
            self.langfuse.event(
                name="error_occurred",
                user_id="user_123",
                input={"query": query},
                output={"error": str(e)},
                metadata={"error_type": type(e).__name__}
            )
            
            return {"status": "error", "error": str(e)}
        
        finally:
            # Always flush the trace
            self.langfuse.flush()

def main():
    """Run advanced examples."""
    tracer = AdvancedTracing()
    
    print("Running advanced LangFuse examples...")
    
    try:
        # Multi-step workflow
        print("\n1. Multi-step Workflow:")
        result1 = tracer.multi_step_workflow("What is machine learning?")
        print(f"Final response: {result1['final_response']}")
        
        # Batch processing
        print("\n2. Batch Processing:")
        queries = ["Hello", "How are you?", "What's the weather?"]
        results2 = tracer.batch_processing_trace(queries)
        print(f"Processed {len(results2)} queries")
        
        # Error handling
        print("\n3. Error Handling:")
        result3 = tracer.error_handling_trace("This will cause an error")
        print(f"Result: {result3}")
        
    except Exception as e:
        print(f"Error running examples: {e}")

if __name__ == "__main__":
    main()
