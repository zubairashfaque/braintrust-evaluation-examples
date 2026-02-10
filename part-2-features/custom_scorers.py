"""
Custom Scorers Examples for Braintrust
Demonstrates inline functions, persistent scorers, and multi-score patterns
"""

from braintrust import Eval
from autoevals import Scorer
import re


# ==============================================================================
# INLINE CUSTOM SCORER (Simple function returning score dict)
# ==============================================================================

def length_scorer(input, output, expected=None):
    """
    Inline custom scorer: Scores based on output length.
    Returns 1.0 if output is between 50-150 chars, scales down outside that range.
    """
    length = len(output)
    if 50 <= length <= 150:
        score = 1.0
    elif length < 50:
        score = length / 50.0  # Too short
    else:
        score = max(0.0, 1.0 - (length - 150) / 150.0)  # Too long

    return {
        "name": "LengthScorer",
        "score": score,
        "metadata": {"length": length}
    }


# ==============================================================================
# PERSISTENT CUSTOM SCORER (Class-based, reusable across evaluations)
# ==============================================================================

class ProfessionalToneScorer(Scorer):
    """
    Persistent custom scorer: Checks for professional language.
    Scores higher for formal tone, lower for casual/slang.
    """

    def __init__(self):
        self.casual_words = {
            "gonna", "wanna", "yeah", "nah", "cool", "awesome",
            "like", "literally", "basically", "um", "uh"
        }
        self.professional_indicators = {
            "however", "therefore", "consequently", "moreover",
            "furthermore", "additionally", "respectfully"
        }

    def __call__(self, input, output, expected=None):
        output_lower = output.lower()
        words = set(re.findall(r'\b\w+\b', output_lower))

        # Count casual vs professional words
        casual_count = len(words & self.casual_words)
        professional_count = len(words & self.professional_indicators)

        # Calculate score
        if casual_count == 0 and professional_count > 0:
            score = 1.0
        elif casual_count == 0:
            score = 0.8
        else:
            score = max(0.0, 0.8 - (casual_count * 0.2))

        return {
            "name": "ProfessionalTone",
            "score": score,
            "metadata": {
                "casual_words_found": casual_count,
                "professional_words_found": professional_count
            }
        }


# ==============================================================================
# MULTI-SCORE CUSTOM SCORER (Returns multiple scores in one function)
# ==============================================================================

def comprehensive_email_scorer(input, output, expected=None):
    """
    Multi-score custom scorer: Returns multiple quality dimensions for emails.
    """
    scores = []

    # Score 1: Has greeting
    has_greeting = any(word in output.lower() for word in ["hello", "hi", "dear", "greetings"])
    scores.append({
        "name": "HasGreeting",
        "score": 1.0 if has_greeting else 0.0
    })

    # Score 2: Has closing
    has_closing = any(word in output.lower() for word in ["regards", "sincerely", "best", "thanks"])
    scores.append({
        "name": "HasClosing",
        "score": 1.0 if has_closing else 0.0
    })

    # Score 3: Appropriate length (200-500 chars for email)
    length = len(output)
    if 200 <= length <= 500:
        length_score = 1.0
    elif length < 200:
        length_score = length / 200.0
    else:
        length_score = max(0.0, 1.0 - (length - 500) / 500.0)

    scores.append({
        "name": "EmailLength",
        "score": length_score,
        "metadata": {"character_count": length}
    })

    # Score 4: No excessive punctuation
    excessive_punct = output.count("!") > 3 or output.count("?") > 2
    scores.append({
        "name": "AppropiatePunctuation",
        "score": 0.0 if excessive_punct else 1.0
    })

    return scores


# ==============================================================================
# EXAMPLE EVALUATION USING CUSTOM SCORERS
# ==============================================================================

def generate_email(input: str) -> str:
    """Mock email generation function"""
    return f"Hello,\n\n{input}\n\nBest regards,\nAssistant"


if __name__ == "__main__":
    # Example evaluation combining built-in and custom scorers
    Eval(
        "Email Generation Quality",
        data=lambda: [
            {
                "input": "Respond to customer inquiry about product availability",
                "expected": "Professional email with greeting and closing"
            },
            {
                "input": "Send follow-up on previous conversation",
                "expected": "Brief professional email"
            },
        ],
        task=generate_email,
        scores=[
            length_scorer,                    # Inline custom scorer
            ProfessionalToneScorer(),        # Persistent class-based scorer
            comprehensive_email_scorer,       # Multi-score scorer
        ],
        metadata={"scorer_type": "custom_demonstration"}
    )
