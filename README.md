# Code Explainer Agent

A LangChain single-agent application that helps beginners understand any block of code.

**Built by:** Rohan Sawant  
**Assignment:** LangChain Single-Agent Assignment — Use Case #3

---

## What It Does

You paste any block of code (Python, JavaScript, SQL, etc.) and the agent:
1. **Explains** what the code does in simple, plain English — no jargon
2. **Rewrites** the code with clear inline comments on every significant line

---

## Agent Flow

```
[User Code Input] --> [explain_code tool] --> [add_inline_comments tool] --> [Final Output]
```

---

## Tools

| Tool | Input | Output |
|------|-------|--------|
| `explain_code` | Raw code snippet | Plain English paragraph explanation |
| `add_inline_comments` | Raw code snippet | Fully commented version of the code |

---

## Setup & Run

### 1. Clone the repo
```bash
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key
```bash
cp .env.example .env
# Edit .env and add your real OpenAI API key
```

### 5. Run the agent
```bash
python code_explainer.py
```

---

## Example

Input:
```python
def factorial(n):
    if n == 0:
        return 1
    else:
        return n * factorial(n - 1)

print(factorial(5))
```

The agent will output a plain English explanation of what factorial does, followed by the same code with helpful inline comments added to every line.
