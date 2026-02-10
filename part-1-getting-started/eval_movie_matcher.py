from braintrust import Eval
from autoevals import ExactMatch
from openai import OpenAI
import os

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def identify_movie(input: str) -> str:
    """
    Task function: Given a plot description, identify the movie.
    Uses GPT-4o-mini with low temperature for consistent evaluation.
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Identify the movie from the description. "
                    "Return only the movie title, with no additional text. "
                    "Always use the US-based title."
                ),
            },
            {"role": "user", "content": input},
        ],
        max_tokens=50,
        temperature=0,  # Deterministic outputs for fair evaluation
    )
    return response.choices[0].message.content.strip()

# Run the evaluation with real LLM calls
Eval(
    "Movie Matcher",
    data=lambda: [
        {
            "input": "A thief steals corporate secrets through dream-sharing technology.",
            "expected": "Inception",
        },
        {
            "input": "A computer hacker learns the true nature of his reality.",
            "expected": "The Matrix",
        },
        {
            "input": "A cowboy doll is threatened when a spaceman toy arrives.",
            "expected": "Toy Story",
        },
        {
            "input": "An orphaned boy discovers he's a wizard on his 11th birthday.",
            "expected": "Harry Potter and the Sorcerer's Stone",
        },
    ],
    task=identify_movie,
    scores=[ExactMatch],         # Returns 1.0 only if output == expected exactly
    metadata={                    # Track experiment configuration for comparison
        "model": "gpt-4o-mini",
        "temperature": 0,
        "prompt_version": "v1",
    },
)

# What happens when you run this:
# 1. Braintrust loads all 4 test cases from the data function
# 2. For each test case, it calls identify_movie(input) (real OpenAI API call)
# 3. ExactMatch scorer compares each output to expected value
# 4. Results uploaded to dashboard with full context: input, output, expected,
#    score, duration, token count, cost
# 5. Terminal prints link to experiment dashboard
#
# Expected results: ~75% score (3/4 matches)
# If model returns "The movie is Inception" instead of "Inception",
# ExactMatch scores 0.0. This shows why prompt engineering matters!
