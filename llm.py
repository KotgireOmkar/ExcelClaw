import os
from groq import Groq

def generate_pandas_code(columns, data_sample, user_prompt):
    """
    Uses Groq API to generate the Python Pandas code required to transform
    a dataframe based on the user's instruction.
    Returns the raw Python code string.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set.")

    client = Groq(api_key=api_key)

    system_prompt = (
        "You are a Python Pandas expert. "
        "When given a user request and a DataFrame schema, you output ONLY valid raw Python code "
        "to transform a pandas DataFrame named `df`. "
        "Do NOT include import statements, function definitions, or markdown formatting. "
        "Just output the raw Python code."
    )

    user_message = f"""The user has an Excel file loaded into a pandas DataFrame named `df`.

Columns: {columns}

First few rows (CSV format):
{data_sample}

User request: "{user_prompt}"

Write ONLY the Python code to modify `df` to achieve this.
- Do not include `import pandas as pd`
- Do not define a function
- Modify `df` in-place or reassign it (e.g., `df = df[df['Age'] > 20]`)
- To add a column: `df['New_Col'] = ...`
- DO NOT wrap in markdown (no ```python)
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.1,
    )

    code = response.choices[0].message.content.strip()

    # Strip markdown code fences if the LLM accidentally includes them
    if code.startswith("```python"):
        code = code[9:]
    if code.startswith("```"):
        code = code[3:]
    if code.endswith("```"):
        code = code[:-3]

    return code.strip()
