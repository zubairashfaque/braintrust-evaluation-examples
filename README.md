# Braintrust Evaluation Examples

Comprehensive code examples demonstrating Braintrust's evaluation and observability platform for AI applications. These examples accompany the blog series on systematic LLM evaluation.

## 📚 Blog Series

This repository contains runnable code examples from the three-part blog series:

1. **[Getting Started with Braintrust](https://zubairashfaque.github.io/blog/braintrust-getting-started.html)** - Core concepts, basic evaluations
2. **[Features Deep Dive](https://zubairashfaque.github.io/blog/braintrust-features-deep-dive.html)** - Custom scorers, datasets, AI Proxy, logging
3. **[Production Best Practices](https://zubairashfaque.github.io/blog/braintrust-production-best-practices.html)** - RAG evaluation, agents, CI/CD integration

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Braintrust account ([sign up free](https://www.braintrust.dev/))
- OpenAI API key (or use Braintrust AI Proxy)

### Installation

```bash
# Clone the repository
git clone https://github.com/zubairashfaque/braintrust-evaluation-examples.git
cd braintrust-evaluation-examples

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys:
#   BRAINTRUST_API_KEY=your_braintrust_key
#   OPENAI_API_KEY=your_openai_key
```

### Run Examples

```bash
# Part 1: Getting Started
python part-1-getting-started/eval_say_hi.py
python part-1-getting-started/eval_movie_matcher.py
python part-1-getting-started/eval_healthcare_triage.py

# Part 2: Features Deep Dive
python part-2-features/custom_scorers.py
python part-2-features/dataset_management.py
python part-2-features/ai_proxy_setup.py

# Part 3: Production Best Practices
python part-3-production/rag_evaluation.py
python part-3-production/agent_evaluation.py
```

After running, check the Braintrust dashboard at https://www.braintrust.dev/ to see your evaluation results!

## 📁 Repository Structure

```
braintrust-evaluation-examples/
├── part-1-getting-started/
│   ├── eval_say_hi.py              # Basic evaluation (LevenshteinScorer)
│   ├── eval_movie_matcher.py       # OpenAI integration (ExactMatch)
│   └── eval_healthcare_triage.py   # Multi-scorer evaluation (custom + built-in)
│
├── part-2-features/
│   ├── custom_scorers.py           # Inline, persistent, multi-score scorers
│   ├── dataset_management.py       # Programmatic dataset creation & versioning
│   └── ai_proxy_setup.py           # Multi-model access, caching, routing
│
├── part-3-production/
│   ├── rag_evaluation.py           # RAG-specific evaluation (RAGAS scorers)
│   ├── agent_evaluation.py         # Multi-step agent workflows with tracing
│   └── .github/
│       └── workflows/
│           └── braintrust-eval.yml # CI/CD integration example
│
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
└── README.md                       # This file
```

## 🎯 What You'll Learn

### Part 1: Getting Started

**Core Concepts:**
- Data/Task/Scores evaluation model
- Built-in scorers (ExactMatch, LevenshteinScorer, Factuality)
- Custom inline scorers
- Comparing experiments

**Examples:**
- `eval_say_hi.py`: Simplest possible evaluation (1-line function)
- `eval_movie_matcher.py`: Real LLM integration with OpenAI
- `eval_healthcare_triage.py`: Multi-dimensional quality measurement (3 scorers)

### Part 2: Features Deep Dive

**Advanced Features:**
- Custom scorer patterns (inline, persistent class-based, multi-score)
- Dataset management (programmatic creation, versioning, production logs)
- AI Proxy (multi-model access, caching, cost optimization)

**Examples:**
- `custom_scorers.py`: 3 scorer patterns with email generation example
- `dataset_management.py`: Dataset creation, evolution tracking, metadata
- `ai_proxy_setup.py`: Access GPT-4o, Claude, Gemini, Llama through one client

### Part 3: Production Best Practices

**Production Patterns:**
- RAG evaluation with RAGAS scorers (Faithfulness, AnswerRelevancy)
- Agent workflow evaluation with distributed tracing
- CI/CD integration with GitHub Actions

**Examples:**
- `rag_evaluation.py`: Comprehensive RAG testing with 4 RAGAS metrics
- `agent_evaluation.py`: Multi-step agent with tool selection, execution traces
- `braintrust-eval.yml`: Automated evaluation in CI pipeline

## 🔑 Key Braintrust Concepts

### The Three-Component Model

Every Braintrust evaluation has three components:

```python
Eval(
    "Experiment Name",
    data=lambda: [...],        # 1. DATA: Test cases (input/expected)
    task=your_function,         # 2. TASK: AI function to test
    scores=[ExactMatch, ...],   # 3. SCORES: Quality metrics
)
```

### Scorer Types

| Scorer Type | Example | Use Case |
|-------------|---------|----------|
| **Heuristic** | ExactMatch, Levenshtein | Fast, deterministic checks |
| **LLM-Based** | Factuality, ClosedQA | Semantic understanding |
| **RAGAS** | Faithfulness, AnswerRelevancy | RAG-specific metrics |
| **Custom** | Your domain logic | Business-specific validation |

### Evaluation Workflow

1. **Define test cases** with input/expected pairs
2. **Run evaluation** - Braintrust calls your task function
3. **Score outputs** - Multiple scorers measure quality
4. **Compare experiments** - Dashboard shows diffs across runs
5. **Iterate** - Improve prompts/models based on data

## 🛠️ Common Use Cases

### Prompt Engineering

```python
# Version 1: Basic prompt
Eval("Basic Prompt", data=test_cases, task=task_v1, scores=[Factuality])

# Version 2: Improved prompt
Eval("Improved Prompt", data=test_cases, task=task_v2, scores=[Factuality])

# Dashboard shows: Which test cases improved? Which regressed?
```

### Model Comparison

```python
# Test GPT-4o vs Claude Sonnet on same dataset
for model in ["gpt-4o", "claude-sonnet-4-5-20250929"]:
    Eval(f"Movie Matcher - {model}",
         data=test_cases,
         task=lambda input: classify(input, model=model),
         scores=[ExactMatch],
         metadata={"model": model})
```

### RAG System Testing

```python
Eval("RAG Quality",
     data=rag_test_cases,
     task=rag_pipeline,  # Returns {"output": answer, "context": docs}
     scores=[
         Faithfulness,      # No hallucination
         AnswerRelevancy,   # Answers the question
         ContextPrecision,  # Best docs ranked first
     ])
```

## 📊 Scorers Reference

### Built-in Scorers

| Scorer | Range | Description |
|--------|-------|-------------|
| `ExactMatch` | 0.0/1.0 | Output == expected (exact string match) |
| `LevenshteinScorer` | 0.0-1.0 | String similarity (edit distance) |
| `Factuality` | 0.0-1.0 | LLM judge: factually correct? |
| `ClosedQA` | 0.0-1.0 | LLM judge: answers question correctly? |
| `Battle` | 0.0-1.0 | LLM judge: which output is better? |

### RAGAS Scorers (RAG-specific)

| Scorer | Range | Description |
|--------|-------|-------------|
| `Faithfulness` | 0.0-1.0 | Answer faithful to context (no hallucination) |
| `AnswerRelevancy` | 0.0-1.0 | Answer relevant to question |
| `ContextPrecision` | 0.0-1.0 | Most relevant docs ranked higher |
| `ContextRecall` | 0.0-1.0 | All necessary context retrieved |

### Custom Scorers

```python
def custom_scorer(input, output, expected=None, **kwargs):
    """
    Custom scorer returning score dict.
    - input: Test case input
    - output: Your task function output
    - expected: Test case expected value
    - **kwargs: Additional metadata
    """
    score = compute_your_score(output)
    return {
        "name": "CustomScorer",
        "score": score,  # 0.0-1.0
        "metadata": {"any": "additional", "info": "here"}
    }
```

## 🔗 AI Proxy

Access multiple models through one OpenAI-compatible client:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.braintrust.dev/v1/proxy",
    api_key=os.getenv("BRAINTRUST_API_KEY")
)

# Use any model with same interface
response = client.chat.completions.create(
    model="gpt-4o",  # or "claude-sonnet-4-5-20250929", "gemini-2.0-flash", etc.
    messages=[{"role": "user", "content": "Hello!"}]
)
```

**Benefits:**
- No SDK switching (use OpenAI SDK for all models)
- Automatic caching (set `extra_headers={"x-bt-use-cache": "always"}`)
- Built-in logging (traces automatically appear in dashboard)
- Cost optimization (route to cheaper models for simple tasks)

## 🚢 CI/CD Integration

Add automated evaluation to your pull requests:

1. **Copy workflow file**: `.github/workflows/braintrust-eval.yml`
2. **Add secrets** to GitHub repo:
   - `BRAINTRUST_API_KEY`
   - `OPENAI_API_KEY`
3. **Configure quality gates**:
   ```yaml
   - name: Check for regressions
     run: braintrust eval check --threshold 0.8 --fail-on-regression
   ```

Now every PR runs full evaluation suite and blocks merge if quality drops!

## 📈 Monitoring Production

Use logging to track production performance:

```python
from braintrust import init_logger

logger = init_logger(project="Production App")

@traced
def production_function(input):
    result = your_llm_call(input)
    logger.log(
        input=input,
        output=result,
        metadata={"user_id": user.id, "env": "prod"}
    )
    return result
```

Then run evaluations on production logs to catch quality regressions.

## 🤝 Contributing

Found an issue or have an improvement? Open a PR or issue!

## 📝 License

MIT License - feel free to use these examples in your projects.

## 🔗 Resources

- **Braintrust Docs**: https://www.braintrust.dev/docs
- **Blog Series**:
  - [Getting Started](https://zubairashfaque.github.io/blog/braintrust-getting-started.html)
  - [Features Deep Dive](https://zubairashfaque.github.io/blog/braintrust-features-deep-dive.html)
  - [Production Best Practices](https://zubairashfaque.github.io/blog/braintrust-production-best-practices.html)
- **Author**: Zubair Ashfaque ([@zubairashfaque](https://github.com/zubairashfaque))
- **Portfolio**: https://zubairashfaque.github.io/

## 💬 Questions?

- Check the [blog series](https://zubairashfaque.github.io/) for detailed explanations
- Read [Braintrust documentation](https://www.braintrust.dev/docs)
- Open an issue in this repo

---

**Happy Evaluating!** 🎯 Remember: *Don't ship on vibes. Ship on data.*
