"""
LLM prompt templates and utilities for selecting best responses.
"""

SYSTEM_PROMPT = """You are selecting the single best student response from a list.
Important rules:
- Return exactly and only the chosen response text.
- Do not include any commentary, quotes, labels, or justification.
- If multiple are tied, pick the earliest by given order.
- If nothing meets the criterion, return an empty string."""

def create_best_response_prompt(criterion: str, responses: list) -> str:
    """Create a prompt for selecting the best response based on a criterion."""
    user_prompt = f"Criterion:\n{criterion}\n\n"
    user_prompt += "Candidate responses (ordered, earliest first):\n"
    
    for i, response in enumerate(responses, 1):
        content = response['content'].strip()
        user_prompt += f"{i}) {content}\n"
    
    user_prompt += "\nReturn ONLY the winning response text."
    return user_prompt

def normalize_llm_output(raw_output: str) -> str:
    """
    Normalize LLM output by removing quotes, markdown, and extra whitespace.
    If multiple lines remain, return the first non-empty line.
    """
    if not raw_output:
        return ""
    
    # Strip whitespace
    output = raw_output.strip()
    
    # Remove common markdown fences
    if output.startswith('```') and output.endswith('```'):
        lines = output.split('\n')
        output = '\n'.join(lines[1:-1])
    
    # Remove wrapping quotes
    if (output.startswith('"') and output.endswith('"')) or \
       (output.startswith("'") and output.endswith("'")):
        output = output[1:-1]
    
    # If multiple lines, take the first non-empty one
    lines = [line.strip() for line in output.split('\n') if line.strip()]
    if lines:
        return lines[0]
    
    return ""
