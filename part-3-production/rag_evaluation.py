"""
RAG System Evaluation Examples for Braintrust
Demonstrates RAGAS scorers and RAG-specific evaluation patterns
"""

from braintrust import Eval
from autoevals import Faithfulness, AnswerRelevancy, ContextPrecision, ContextRecall
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ==============================================================================
# MOCK RAG SYSTEM (Replace with your actual RAG implementation)
# ==============================================================================

def mock_rag_system(query: str) -> dict:
    """
    Mock RAG system that returns answer + retrieved context.
    In production, this would be your actual RAG pipeline.
    """

    # Mock knowledge base
    knowledge_base = {
        "braintrust": {
            "context": [
                "Braintrust is an evaluation and observability platform for AI applications.",
                "It provides tools for testing LLM outputs, logging traces, and comparing experiments.",
                "Key features include: dataset management, custom scorers, AI Proxy, and CI/CD integration."
            ],
            "answer": "Braintrust is an evaluation platform that helps teams systematically test and improve AI applications through datasets, scorers, and experiment tracking."
        },
        "ragas": {
            "context": [
                "RAGAS (Retrieval-Augmented Generation Assessment) is a framework for evaluating RAG systems.",
                "It includes metrics like Faithfulness, Context Precision, Context Recall, and Answer Relevancy.",
                "These metrics measure different aspects of retrieval quality and generation quality."
            ],
            "answer": "RAGAS is an evaluation framework specifically designed for RAG systems, providing metrics to assess both retrieval and generation quality."
        },
        "rag": {
            "context": [
                "RAG (Retrieval-Augmented Generation) combines document retrieval with LLM generation.",
                "First, relevant documents are retrieved from a knowledge base using embeddings.",
                "Then, the LLM generates an answer using the retrieved context."
            ],
            "answer": "RAG is a technique that enhances LLM responses by first retrieving relevant documents from a knowledge base, then using that context to generate informed answers."
        }
    }

    # Simple keyword-based retrieval for demo
    query_lower = query.lower()
    if "braintrust" in query_lower:
        return knowledge_base["braintrust"]
    elif "ragas" in query_lower or "metric" in query_lower:
        return knowledge_base["ragas"]
    elif "rag" in query_lower or "retrieval" in query_lower:
        return knowledge_base["rag"]
    else:
        return {
            "context": ["No relevant documents found."],
            "answer": "I don't have information about that topic."
        }


# ==============================================================================
# EXAMPLE 1: Basic RAG Evaluation with RAGAS Scorers
# ==============================================================================

def rag_task_with_context(input: str) -> dict:
    """
    Task function that returns both answer and retrieved context.
    RAGAS scorers need the context to evaluate retrieval quality.
    """
    result = mock_rag_system(input)

    return {
        "output": result["answer"],
        "context": result["context"],  # Required for RAGAS scorers
    }


# ==============================================================================
# EXAMPLE 2: Comprehensive RAG Evaluation
# ==============================================================================

Eval(
    "RAG System Quality",
    data=lambda: [
        {
            "input": "What is Braintrust?",
            "expected": "An evaluation platform for AI applications",
            "metadata": {
                "category": "product",
                "difficulty": "easy"
            }
        },
        {
            "input": "Explain the RAGAS evaluation framework",
            "expected": "A framework for evaluating RAG systems with metrics like faithfulness and relevancy",
            "metadata": {
                "category": "technical",
                "difficulty": "medium"
            }
        },
        {
            "input": "How does RAG work?",
            "expected": "RAG retrieves relevant documents and uses them to generate informed answers",
            "metadata": {
                "category": "technical",
                "difficulty": "medium"
            }
        },
        {
            "input": "What are the main features of Braintrust?",
            "expected": "Dataset management, custom scorers, AI Proxy, and CI/CD integration",
            "metadata": {
                "category": "product",
                "difficulty": "medium"
            }
        },
    ],
    task=rag_task_with_context,
    scores=[
        Faithfulness,        # Is the answer faithful to the retrieved context? (no hallucination)
        AnswerRelevancy,     # Is the answer relevant to the question?
        ContextPrecision,    # Are the most relevant contexts ranked higher?
        ContextRecall,       # Did we retrieve all necessary context to answer the question?
    ],
    metadata={
        "model": "gpt-4o-mini",
        "retrieval_method": "mock_keyword_based",
        "evaluation_version": "v1.0"
    }
)


# ==============================================================================
# EXAMPLE 3: RAG Evaluation with Custom Context Scorer
# ==============================================================================

def context_length_scorer(input, output, expected=None, **kwargs):
    """
    Custom scorer: Checks if retrieved context is appropriately sized.
    Too little context = incomplete information.
    Too much context = noisy, expensive.
    """
    context = kwargs.get("context", [])

    if isinstance(context, list):
        total_length = sum(len(c) for c in context)
        num_chunks = len(context)
    else:
        total_length = len(context)
        num_chunks = 1

    # Optimal range: 500-2000 characters, 2-5 chunks
    if 500 <= total_length <= 2000 and 2 <= num_chunks <= 5:
        score = 1.0
    elif total_length < 500:
        score = total_length / 500.0  # Too little context
    elif total_length > 2000:
        score = max(0.3, 1.0 - (total_length - 2000) / 3000.0)  # Too much context
    else:
        score = 0.8  # Chunk count suboptimal but length OK

    return {
        "name": "ContextLength",
        "score": score,
        "metadata": {
            "total_chars": total_length,
            "num_chunks": num_chunks
        }
    }


# ==============================================================================
# EXAMPLE 4: Comparing RAG Configurations
# ==============================================================================

def evaluate_rag_configuration(retrieval_method: str, top_k: int):
    """
    Compare different RAG configurations (retrieval methods, top-k values).
    Run multiple evaluations and compare in Braintrust dashboard.
    """

    def rag_task_variant(input: str) -> dict:
        # In production, this would use the actual retrieval_method and top_k
        result = mock_rag_system(input)
        return {
            "output": result["answer"],
            "context": result["context"][:top_k],  # Simulate top_k
        }

    Eval(
        "RAG Configuration Comparison",
        data=lambda: [
            {"input": "What is Braintrust?", "expected": "An evaluation platform for AI"},
            {"input": "How does RAG work?", "expected": "RAG retrieves documents and generates answers"},
        ],
        task=rag_task_variant,
        scores=[Faithfulness, AnswerRelevancy, ContextPrecision],
        metadata={
            "retrieval_method": retrieval_method,
            "top_k": top_k,
            "experiment": "rag_config_comparison"
        }
    )


if __name__ == "__main__":
    print("RAG Evaluation Examples\n" + "="*50)

    # Example 1: Basic RAG evaluation
    print("\n1. Running comprehensive RAG evaluation...")
    # The Eval call above will run automatically when imported

    # Example 2: Compare different configurations
    print("\n2. Comparing RAG configurations...")
    # evaluate_rag_configuration("semantic_search", top_k=3)
    # evaluate_rag_configuration("hybrid_search", top_k=5)
    # Compare results in Braintrust dashboard to see which performs better

    print("\n✓ RAG evaluation examples completed!")
    print("\nNext steps:")
    print("1. Replace mock_rag_system with your actual RAG implementation")
    print("2. Add more test cases covering edge cases and failure modes")
    print("3. Compare different retrieval strategies (semantic, keyword, hybrid)")
    print("4. Track metrics over time as you improve your RAG system")
