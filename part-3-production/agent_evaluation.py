"""
Agent Evaluation Examples for Braintrust
Demonstrates evaluating multi-step agent workflows with logging and traces
"""

from braintrust import Eval, traced, current_span
from autoevals import Factuality, LevenshteinScorer
from openai import OpenAI
import os
import time

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ==============================================================================
# AGENT TOOLS (Mock implementations)
# ==============================================================================

@traced
def search_knowledge_base(query: str) -> str:
    """Mock tool: Search knowledge base"""
    time.sleep(0.1)  # Simulate latency
    current_span().log(
        input=query,
        metadata={"tool": "search", "database": "main_kb"}
    )

    # Mock search results
    results = {
        "python": "Python is a high-level programming language known for readability.",
        "machine learning": "Machine learning is a subset of AI focused on learning from data.",
        "api": "API (Application Programming Interface) allows software to communicate."
    }

    for key, value in results.items():
        if key in query.lower():
            return value

    return "No relevant information found."


@traced
def calculate(expression: str) -> str:
    """Mock tool: Perform calculation"""
    time.sleep(0.05)
    current_span().log(
        input=expression,
        metadata={"tool": "calculator"}
    )

    try:
        # SECURITY WARNING: eval() is dangerous! Use a safe math parser in production
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


@traced
def get_current_time() -> str:
    """Mock tool: Get current time"""
    current_span().log(metadata={"tool": "time_api"})
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ==============================================================================
# AGENT IMPLEMENTATION WITH TRACING
# ==============================================================================

@traced
def agent_decide_tool(query: str) -> dict:
    """
    Agent reasoning: Decide which tool to use based on query.
    This is where you'd use LLM for tool selection in production.
    """

    query_lower = query.lower()

    if any(word in query_lower for word in ["what", "explain", "define", "tell me about"]):
        tool = "search_knowledge_base"
        reason = "Query is asking for information/definition"
    elif any(word in query_lower for word in ["calculate", "compute", "math", "+", "-", "*", "/"]):
        tool = "calculate"
        reason = "Query involves mathematical calculation"
    elif any(word in query_lower for word in ["time", "date", "when"]):
        tool = "get_current_time"
        reason = "Query is asking about current time/date"
    else:
        tool = "search_knowledge_base"
        reason = "Default to knowledge base search"

    decision = {"tool": tool, "reason": reason}

    current_span().log(
        input=query,
        output=decision,
        metadata={"step": "tool_selection"}
    )

    return decision


@traced
def agent_execute_tool(tool_name: str, query: str) -> str:
    """Execute the selected tool"""

    if tool_name == "search_knowledge_base":
        return search_knowledge_base(query)
    elif tool_name == "calculate":
        # Extract expression from query (simplified for demo)
        expression = query.replace("calculate", "").replace("compute", "").strip()
        return calculate(expression)
    elif tool_name == "get_current_time":
        return get_current_time()
    else:
        return "Unknown tool"


@traced
def agent_generate_response(query: str, tool_result: str) -> str:
    """Generate final response using tool result"""

    prompt = f"""Given the user query and tool result, generate a helpful response.

Query: {query}
Tool Result: {tool_result}

Response:"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=100
    )

    final_response = response.choices[0].message.content.strip()

    current_span().log(
        input={"query": query, "tool_result": tool_result},
        output=final_response,
        metadata={"step": "response_generation", "model": "gpt-4o-mini"}
    )

    return final_response


@traced
def multi_step_agent(query: str) -> str:
    """
    Complete agent workflow with multiple traced steps.
    Each step is logged separately for observability.
    """

    # Step 1: Decide which tool to use
    decision = agent_decide_tool(query)

    # Step 2: Execute the selected tool
    tool_result = agent_execute_tool(decision["tool"], query)

    # Step 3: Generate final response
    final_response = agent_generate_response(query, tool_result)

    # Log overall agent execution
    current_span().log(
        input=query,
        output=final_response,
        metadata={
            "tool_used": decision["tool"],
            "tool_reasoning": decision["reason"],
            "workflow": "multi_step_agent"
        }
    )

    return final_response


# ==============================================================================
# EXAMPLE 1: Basic Agent Evaluation
# ==============================================================================

Eval(
    "Multi-Step Agent",
    data=lambda: [
        {
            "input": "What is Python?",
            "expected": "Python is a high-level programming language",
            "metadata": {"query_type": "knowledge", "expected_tool": "search"}
        },
        {
            "input": "Calculate 15 * 8",
            "expected": "120",
            "metadata": {"query_type": "math", "expected_tool": "calculate"}
        },
        {
            "input": "Tell me about machine learning",
            "expected": "Machine learning is a subset of AI",
            "metadata": {"query_type": "knowledge", "expected_tool": "search"}
        },
    ],
    task=multi_step_agent,
    scores=[
        Factuality,           # Is the response factually correct?
        LevenshteinScorer,    # How close is it to expected answer?
    ],
    metadata={
        "model": "gpt-4o-mini",
        "agent_type": "multi_step_with_tools",
        "version": "v1.0"
    }
)


# ==============================================================================
# EXAMPLE 2: Custom Agent Scorer (Tool Selection Accuracy)
# ==============================================================================

def tool_selection_scorer(input, output, expected=None, **kwargs):
    """
    Custom scorer: Did the agent select the correct tool?
    Requires test case metadata specifying expected_tool.
    """
    metadata = kwargs.get("metadata", {})
    expected_tool = metadata.get("expected_tool")

    if not expected_tool:
        return {
            "name": "ToolSelection",
            "score": None,
            "metadata": {"error": "No expected_tool in test case metadata"}
        }

    # Check if the correct tool was used (this would come from trace logs in production)
    # For demo, we infer from output
    query_lower = input.lower()

    if expected_tool == "search":
        correct = any(word in output.lower() for word in ["python", "programming", "language", "machine learning"])
    elif expected_tool == "calculate":
        correct = any(char.isdigit() for char in output)
    else:
        correct = True

    return {
        "name": "ToolSelection",
        "score": 1.0 if correct else 0.0,
        "metadata": {
            "expected_tool": expected_tool,
            "tool_used_correctly": correct
        }
    }


# ==============================================================================
# EXAMPLE 3: Agent Latency Scorer
# ==============================================================================

def agent_latency_scorer(input, output, expected=None, **kwargs):
    """
    Custom scorer: Measure agent execution time.
    Penalize slow responses (> 2 seconds).
    """

    # In production, you'd get this from trace logs
    # For demo, we'll use a mock value
    mock_latency = 0.5  # seconds

    if mock_latency < 1.0:
        score = 1.0
    elif mock_latency < 2.0:
        score = 0.8
    elif mock_latency < 3.0:
        score = 0.5
    else:
        score = 0.2

    return {
        "name": "AgentLatency",
        "score": score,
        "metadata": {
            "latency_seconds": mock_latency,
            "threshold_1s": mock_latency < 1.0,
            "threshold_2s": mock_latency < 2.0
        }
    }


# ==============================================================================
# EXAMPLE 4: Comprehensive Agent Evaluation
# ==============================================================================

def evaluate_agent_with_all_scorers():
    """
    Run comprehensive agent evaluation with multiple quality dimensions.
    """

    Eval(
        "Agent Comprehensive Quality",
        data=lambda: [
            {
                "input": "What is an API?",
                "expected": "API allows software to communicate",
                "metadata": {"query_type": "knowledge", "expected_tool": "search"}
            },
            {
                "input": "Calculate 42 + 58",
                "expected": "100",
                "metadata": {"query_type": "math", "expected_tool": "calculate"}
            },
        ],
        task=multi_step_agent,
        scores=[
            Factuality,               # Correctness
            LevenshteinScorer,        # String similarity
            tool_selection_scorer,    # Tool selection accuracy
            agent_latency_scorer,     # Performance
        ],
        metadata={
            "evaluation_type": "comprehensive",
            "includes_custom_scorers": True
        }
    )


if __name__ == "__main__":
    print("Agent Evaluation Examples\n" + "="*50)

    print("\n1. Running basic agent evaluation...")
    # The Eval call above will run automatically

    print("\n2. Running comprehensive evaluation with custom scorers...")
    # evaluate_agent_with_all_scorers()

    print("\n✓ Agent evaluation examples completed!")
    print("\nKey observations:")
    print("- Each agent step is traced separately (tool selection, execution, response generation)")
    print("- Traces show tool reasoning and execution details")
    print("- Custom scorers can evaluate agent-specific metrics (tool selection, latency)")
    print("- Full agent workflow is logged for debugging and optimization")
    print("\nView traces in Braintrust dashboard to see:")
    print("- Which tool was selected and why")
    print("- How long each step took")
    print("- What data was passed between steps")
    print("- Where failures occurred (if any)")
