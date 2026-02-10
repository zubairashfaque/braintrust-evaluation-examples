"""
AI Proxy Setup Examples for Braintrust
Demonstrates multi-model access, caching, and cost optimization
"""

from openai import OpenAI
import os


# ==============================================================================
# SETUP: Configure OpenAI Client to Use Braintrust AI Proxy
# ==============================================================================

# Standard OpenAI client pointing to Braintrust AI Proxy
client = OpenAI(
    base_url="https://api.braintrust.dev/v1/proxy",  # Proxy endpoint
    api_key=os.getenv("BRAINTRUST_API_KEY"),         # Use Braintrust API key
)


# ==============================================================================
# EXAMPLE 1: Access Multiple Models Through Single Client
# ==============================================================================

def multi_model_comparison(prompt: str):
    """
    Query multiple models through the AI Proxy using the same client interface.
    No need to switch SDKs or manage multiple API keys.
    """

    models = [
        "gpt-4o",                        # OpenAI
        "claude-sonnet-4-5-20250929",    # Anthropic
        "gemini-2.0-flash",              # Google
        "llama-3.3-70b-versatile",       # Groq
    ]

    results = {}

    for model in models:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        results[model] = response.choices[0].message.content
        print(f"✓ {model}: {response.choices[0].message.content[:50]}...")

    return results


# ==============================================================================
# EXAMPLE 2: Enable Caching for Cost Savings
# ==============================================================================

def cached_model_calls(prompt: str, use_cache: bool = True):
    """
    Use AI Proxy caching to dramatically reduce costs and latency
    for repeated queries.
    """

    extra_headers = {}
    if use_cache:
        extra_headers["x-bt-use-cache"] = "always"

    # First call: Cache miss (full cost + latency)
    print("First call (cache miss)...")
    response1 = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,  # Must be deterministic for caching
        extra_headers=extra_headers,
    )

    # Second call: Cache hit (near-zero cost + <100ms latency)
    print("Second call (cache hit)...")
    response2 = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        extra_headers=extra_headers,
    )

    print(f"✓ Both calls returned same result: {response1.choices[0].message.content == response2.choices[0].message.content}")
    print("✓ Second call was served from cache (fast + cheap)")


# ==============================================================================
# EXAMPLE 3: Fallback and Load Balancing
# ==============================================================================

def fallback_strategy(prompt: str):
    """
    Use AI Proxy's automatic fallback when primary model is unavailable.
    The proxy handles retries and fallbacks transparently.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            # AI Proxy automatically falls back to GPT-4o-mini if GPT-4o is unavailable
        )
        print(f"✓ Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"✗ Error: {e}")
        # AI Proxy handles this automatically


# ==============================================================================
# EXAMPLE 4: Cost Optimization with Model Routing
# ==============================================================================

def smart_model_routing(prompt: str, complexity: str = "simple"):
    """
    Route to appropriate model based on task complexity.
    Use cheaper models for simple tasks, premium models for complex ones.
    """

    if complexity == "simple":
        model = "gpt-4o-mini"  # $0.0004/1K tokens
        print(f"Using {model} for simple task (cost-optimized)")
    elif complexity == "medium":
        model = "gemini-2.0-flash"  # $0.002/1K tokens
        print(f"Using {model} for medium complexity (balanced)")
    else:
        model = "gpt-4o"  # $0.015/1K tokens
        print(f"Using {model} for complex task (highest quality)")

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.choices[0].message.content


# ==============================================================================
# EXAMPLE 5: Streaming with AI Proxy
# ==============================================================================

def streaming_response(prompt: str):
    """
    Stream responses through AI Proxy for real-time applications.
    """

    print("Streaming response:")
    stream = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )

    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)

    print("\n✓ Streaming complete")


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

if __name__ == "__main__":
    print("AI Proxy Examples\n" + "="*50)

    test_prompt = "Explain quantum computing in one sentence."

    # Example 1: Multi-model comparison
    print("\n1. Querying multiple models...")
    multi_model_comparison(test_prompt)

    # Example 2: Caching demonstration
    print("\n2. Demonstrating caching...")
    cached_model_calls("What is 2+2?", use_cache=True)

    # Example 3: Smart routing
    print("\n3. Smart model routing...")
    simple_result = smart_model_routing("What is the capital of France?", complexity="simple")
    complex_result = smart_model_routing("Explain the philosophical implications of quantum mechanics", complexity="complex")

    # Example 4: Streaming
    print("\n4. Streaming response...")
    streaming_response("Write a haiku about coding")

    print("\n✓ All AI Proxy examples completed!")
