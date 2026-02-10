from braintrust import Eval
from autoevals import LevenshteinScorer

# Every evaluation has exactly three components:
# 1. Data: test cases with input and expected output
# 2. Task: your AI function (here, a simple string concatenation)
# 3. Scores: metrics that measure output quality

Eval(
    "Say Hi Bot",                              # Project name
    data=lambda: [                             # DATA: test cases
        {"input": "Foo", "expected": "Hi Foo"},
        {"input": "Bar", "expected": "Hello Bar"},
    ],
    task=lambda input: "Hi " + input,          # TASK: your function
    scores=[LevenshteinScorer],                # SCORES: quality metrics
)

# Run with: braintrust eval eval_say_hi.py
# First run output:
#   50.00% 'LevenshteinScorer' score
#   (Scores 1.0 for "Hi Foo" match, 0.0 for "Hi Bar" vs "Hello Bar")
#
# Modify task to: lambda input: "Hello " + input
# Second run output:
#   100.00% (+50.00%) 'LevenshteinScorer' score (1 improvement, 0 regressions)
#
# Braintrust automatically compares against previous run and highlights improvements
