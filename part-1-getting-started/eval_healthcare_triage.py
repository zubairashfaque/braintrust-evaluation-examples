from braintrust import Eval
from autoevals import Factuality, LevenshteinScorer
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define triage categories and system prompt
TRIAGE_PROMPT = """You are a medical triage assistant. Given patient symptoms,
classify urgency as exactly one of: EMERGENCY, URGENT, STANDARD, LOW-PRIORITY.
Return ONLY the classification label, nothing else."""

def triage_patient(input: str) -> str:
    """
    Task function: classify patient symptom urgency.
    Returns one of four predefined triage categories.
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": TRIAGE_PROMPT},
            {"role": "user", "content": f"Patient symptoms: {input}"},
        ],
        max_tokens=20,
        temperature=0.1,  # Low temperature for consistent classifications
    )
    return response.choices[0].message.content.strip()

# Custom scorer: checks if output is a valid triage category
def valid_category(input, output, expected):
    """
    Custom scorer that returns 1.0 if output is a valid category, 0.0 otherwise.
    This catches cases where the LLM returns invalid responses.
    """
    valid = {"EMERGENCY", "URGENT", "STANDARD", "LOW-PRIORITY"}
    return {
        "name": "ValidCategory",
        "score": 1.0 if output in valid else 0.0,
    }

# Run comprehensive evaluation with multiple scorers
Eval(
    "Healthcare Triage",
    data=lambda: [
        {
            "input": "Severe chest pain, shortness of breath, sweating, radiating to left arm",
            "expected": "EMERGENCY",
            "metadata": {"department": "cardiology"},
        },
        {
            "input": "Persistent cough for 3 weeks, mild fever, fatigue",
            "expected": "URGENT",
            "metadata": {"department": "pulmonology"},
        },
        {
            "input": "Annual checkup, no complaints, requesting routine blood work",
            "expected": "LOW-PRIORITY",
            "metadata": {"department": "general"},
        },
        {
            "input": "Sprained ankle while playing basketball, can bear weight",
            "expected": "STANDARD",
            "metadata": {"department": "orthopedics"},
        },
        {
            "input": "Sudden severe headache, confusion, difficulty speaking",
            "expected": "EMERGENCY",
            "metadata": {"department": "neurology"},
        },
    ],
    task=triage_patient,
    scores=[
        LevenshteinScorer,   # How close is output string to expected?
        Factuality,          # LLM-as-judge: is classification factually appropriate?
        valid_category,      # Custom: is output a valid triage category?
    ],
    metadata={
        "model": "gpt-4o-mini",
        "temperature": 0.1,
        "prompt_version": "triage-v1",
    },
)

# Dashboard shows 5 test cases, each scored across 3 dimensions:
# - LevenshteinScorer: string similarity (detects typos/variations)
# - Factuality: semantic correctness (LLM judge checks if classification makes sense)
# - ValidCategory: format validity (ensures output is one of 4 allowed values)
#
# To compare models:
# 1. Change model to "claude-sonnet-4-5-20250929" (via Anthropic SDK or Braintrust AI Proxy)
# 2. Update metadata: {"model": "claude-sonnet", "prompt_version": "triage-v1"}
# 3. Run again
# 4. Dashboard shows side-by-side diff: which test cases improved/regressed
#
# This is how teams systematically compare models based on data, not vibes.
