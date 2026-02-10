"""
Dataset Management Examples for Braintrust
Demonstrates programmatic dataset creation, updates, and versioning
"""

from braintrust import init_dataset
import json


# ==============================================================================
# EXAMPLE 1: Create Dataset Programmatically
# ==============================================================================

def create_sentiment_dataset():
    """Create a sentiment analysis test dataset"""

    # Initialize dataset (creates if doesn't exist)
    dataset = init_dataset(
        project="Sentiment Analysis",
        name="Customer Reviews Dataset",
        description="Test cases for sentiment classification"
    )

    # Add test cases programmatically
    test_cases = [
        {
            "input": "This product exceeded my expectations! Absolutely love it.",
            "expected": "positive",
            "metadata": {"source": "amazon", "category": "electronics"}
        },
        {
            "input": "Terrible quality. Broke after one week. Very disappointed.",
            "expected": "negative",
            "metadata": {"source": "amazon", "category": "electronics"}
        },
        {
            "input": "It's okay, nothing special. Does the job I guess.",
            "expected": "neutral",
            "metadata": {"source": "amazon", "category": "electronics"}
        },
        {
            "input": "Not bad, but could be better. Missing some features.",
            "expected": "mixed",
            "metadata": {"source": "amazon", "category": "electronics"}
        },
    ]

    # Insert records into dataset
    for case in test_cases:
        dataset.insert(**case)

    print(f"✓ Created dataset with {len(test_cases)} test cases")
    return dataset


# ==============================================================================
# EXAMPLE 2: Load Dataset from Production Logs
# ==============================================================================

def create_dataset_from_production_logs(log_file_path):
    """
    Extract test cases from production logs and create a dataset.
    Useful for building evaluation datasets from real-world usage.
    """

    dataset = init_dataset(
        project="Production RAG System",
        name="Real User Queries",
        description="Test cases extracted from production logs"
    )

    # Simulate loading from production logs (replace with actual log parsing)
    with open(log_file_path, 'r') as f:
        logs = json.load(f)

    for log_entry in logs:
        if log_entry.get("score", 0) > 0.8:  # Only high-quality examples
            dataset.insert(
                input=log_entry["user_query"],
                expected=log_entry["assistant_response"],
                metadata={
                    "timestamp": log_entry["timestamp"],
                    "session_id": log_entry["session_id"],
                    "score": log_entry["score"]
                }
            )

    print(f"✓ Created dataset from production logs")
    return dataset


# ==============================================================================
# EXAMPLE 3: Version and Update Datasets
# ==============================================================================

def version_dataset_evolution():
    """
    Demonstrate dataset versioning and evolution over time.
    Each version builds on the previous, tracking improvements.
    """

    # Version 1.0: Initial baseline
    dataset_v1 = init_dataset(
        project="Chatbot Evaluation",
        name="Support Queries v1.0",
        description="Initial test dataset with 50 common queries"
    )

    # Add base test cases
    base_cases = [
        {"input": "How do I reset my password?", "expected": "password_reset_instructions"},
        {"input": "What are your business hours?", "expected": "business_hours_info"},
        # ... 48 more cases
    ]

    for case in base_cases[:2]:  # Simplified for example
        dataset_v1.insert(**case)

    print("✓ Created v1.0 (50 base cases)")

    # Version 1.1: Add edge cases discovered in production
    dataset_v1_1 = init_dataset(
        project="Chatbot Evaluation",
        name="Support Queries v1.1",
        description="Added 10 edge cases from production failures"
    )

    # Copy existing cases and add new ones
    for case in base_cases[:2]:
        dataset_v1_1.insert(**case)

    # Add edge cases
    edge_cases = [
        {"input": "Password reset not working!!!", "expected": "escalate_to_human"},
        {"input": "Are you open on Christmas?", "expected": "holiday_hours_info"},
    ]

    for case in edge_cases:
        dataset_v1_1.insert(**case)

    print("✓ Created v1.1 (60 cases: 50 base + 10 edge)")

    # Version 2.0: Major update with new categories
    dataset_v2 = init_dataset(
        project="Chatbot Evaluation",
        name="Support Queries v2.0",
        description="Major update: added billing and technical categories"
    )

    # This would include all previous + new categories
    print("✓ Created v2.0 (100 cases: previous 60 + 40 new categories)")

    return dataset_v1, dataset_v1_1, dataset_v2


# ==============================================================================
# EXAMPLE 4: Dataset with Rich Metadata
# ==============================================================================

def create_rag_evaluation_dataset():
    """
    Create a RAG evaluation dataset with metadata for context and sources.
    """

    dataset = init_dataset(
        project="RAG System Evaluation",
        name="Document QA Dataset",
        description="Questions with context and expected answers for RAG testing"
    )

    test_cases = [
        {
            "input": "What is the company's return policy?",
            "expected": "30-day money-back guarantee for all products",
            "metadata": {
                "context": "Our company offers a 30-day money-back guarantee...",
                "source_document": "policy_handbook.pdf",
                "page": 15,
                "difficulty": "easy",
                "category": "policy"
            }
        },
        {
            "input": "How do I integrate the API with Python?",
            "expected": "Use pip install our-sdk, then import and initialize with API key",
            "metadata": {
                "context": "To integrate with Python, first install our SDK...",
                "source_document": "api_docs.md",
                "section": "Python Integration",
                "difficulty": "medium",
                "category": "technical"
            }
        },
    ]

    for case in test_cases:
        dataset.insert(**case)

    print(f"✓ Created RAG dataset with rich metadata")
    return dataset


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

if __name__ == "__main__":
    print("Dataset Management Examples\n" + "="*50)

    # Example 1: Basic dataset creation
    print("\n1. Creating sentiment analysis dataset...")
    create_sentiment_dataset()

    # Example 2: Production logs (would need actual log file)
    # create_dataset_from_production_logs("production_logs.json")

    # Example 3: Dataset versioning
    print("\n3. Demonstrating dataset versioning...")
    version_dataset_evolution()

    # Example 4: RAG dataset with metadata
    print("\n4. Creating RAG evaluation dataset...")
    create_rag_evaluation_dataset()

    print("\n✓ All dataset examples completed!")
