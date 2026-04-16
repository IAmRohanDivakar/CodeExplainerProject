"""
===========================================================================
 CODE EXPLAINER -- A Beginner's LangChain Single-Agent Project
===========================================================================

 WHAT THIS PROJECT TEACHES YOU:
   1. How LangChain works (chains, prompts, LLMs, tools, agents)
   2. How to build a SINGLE AGENT that uses tools
   3. How to connect LangChain to OpenAI
   4. How prompt templates shape LLM output
   5. How an agent "thinks" using a tool-calling loop

 HOW THIS PROJECT FLOWS:
   1. User pastes a block of code (any language)
   2. Agent calls explain_code tool        -> plain English explanation
   3. Agent calls add_inline_comments tool -> code rewritten with comments
   4. Agent returns both to the user

 KEY LANGCHAIN COMPONENTS USED:
   - ChatOpenAI      : LLM wrapper that sends prompts to OpenAI's GPT API
   - PromptTemplate  : Template with {placeholders} filled before sending to LLM
   - @tool decorator : Turns a Python function into a tool the agent can call
   - create_agent    : Wires LLM + tools + system prompt into a runnable agent

 SETUP:
   1. pip install -r requirements.txt
   2. Copy .env.example to .env and add your OpenAI API key
   3. python code_explainer.py
===========================================================================
"""

import logging
import sys
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("CodeExplainer")

logger.info("Starting Code Explainer Agent...")

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key.startswith("sk-your"):
    logger.error("OPENAI_API_KEY not set! Copy .env.example to .env and add your key.")
    sys.exit(1)

logger.info("API key loaded successfully")
logger.info("All LangChain components imported")
logger.info("Initializing the LLM (OpenAI GPT)...")

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.3,
    verbose=True,
)

logger.info("LLM initialized: model=gpt-4.1-mini, temperature=0.3")
logger.info("Defining agent tools...")


@tool
def explain_code(code_snippet: str) -> str:
    """
    Explains what a block of code does in simple, plain English.
    No jargon. Suitable for a complete beginner.
    Use this tool FIRST when the user provides a code snippet.
    Input should be the raw code snippet (any programming language).
    Returns a paragraph-style plain English explanation.
    """
    logger.info("[Tool: explain_code] Received code snippet.")

    explain_prompt = PromptTemplate(
        input_variables=["code"],
        template="""You are a patient coding tutor helping a complete beginner.

A user has shared the following code with you:

{code}

Explain what this code does in simple, plain English.
- No technical jargon
- Write in clear paragraphs
- Imagine you are explaining to someone who has never coded before
- Cover: what the code does, how it works step by step, and what the final result is

Return ONLY the explanation, nothing else.""",
    )

    formatted_prompt = explain_prompt.format(code=code_snippet)
    logger.info("[Tool: explain_code] Sending prompt to LLM...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: explain_code] Explanation created successfully!")
    return str(response.content)


@tool
def add_inline_comments(code_snippet: str) -> str:
    """
    Rewrites the given code with clear, helpful inline comments on every significant line.
    Use this tool AFTER explain_code to produce the commented version.
    Input should be the raw code snippet (any programming language).
    Returns the fully commented version of the code.
    """
    logger.info("[Tool: add_inline_comments] Adding inline comments to the code...")

    comments_prompt = PromptTemplate(
        input_variables=["code"],
        template="""You are a patient coding tutor helping a complete beginner understand code.

A user has shared the following code:

{code}

Rewrite this code with clear, helpful inline comments added to every significant line.
- Each comment should explain what that specific line does in plain English
- Keep the original code intact — only add comments, do not change the logic
- Comments should be beginner-friendly and easy to understand

Return ONLY the commented code, nothing else.""",
    )

    formatted_prompt = comments_prompt.format(code=code_snippet)
    logger.info("[Tool: add_inline_comments] Sending to LLM for commenting...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: add_inline_comments] Comments added successfully!")
    return str(response.content)


tools = [explain_code, add_inline_comments]
logger.info(f"Tools registered: {[t.name for t in tools]}")
logger.info("Creating the agent...")

SYSTEM_PROMPT = """You are a patient coding tutor who makes any code understandable for beginners.

When the user gives you a block of code, follow these steps:
1. First, use the explain_code tool to explain what the code does in plain English.
2. Then, use the add_inline_comments tool to rewrite the code with helpful comments on every line.
3. Return both the explanation and the commented code to the user.

Always use both tools in order: explain first, then add comments."""

agent_graph = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    debug=True,
)

logger.info("Agent created and ready to run!")


def run_code_explainer(code_input: str) -> str:
    """
    Main function to run the code explainer agent.

    Args:
        code_input: A block of code in any programming language.
                    Example: a Python function, a JavaScript snippet, a SQL query

    Returns:
        A plain English explanation + the fully commented version of the code.
    """
    logger.info("=" * 60)
    logger.info(f"USER'S CODE INPUT:\n{code_input}")
    logger.info("=" * 60)
    logger.info("Agent is now thinking... watch the tool-calling loop below!")
    logger.info("-" * 60)

    result = agent_graph.invoke(
        {"messages": [HumanMessage(content=code_input)]}
    )

    final_output = result["messages"][-1].content

    logger.info("-" * 60)
    logger.info("Agent finished!")
    logger.info("=" * 60)

    return final_output


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  CODE EXPLAINER AGENT")
    print("  Powered by LangChain + OpenAI")
    print("=" * 60)
    print("\nPaste any block of code and the agent will explain it")
    print("in plain English and add helpful inline comments.\n")
    print("Type 'quit' to exit.\n")

    while True:
        print("Paste your code below (type END on a new line when done):")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)

        code_input = "\n".join(lines).strip()

        if not code_input:
            print("Please paste some code.\n")
            continue

        if code_input.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! Happy coding!")
            break

        try:
            output = run_code_explainer(code_input)

            print("\n" + "=" * 60)
            print("AGENT OUTPUT:")
            print("=" * 60)
            print(output)
            print("=" * 60 + "\n")

        except Exception as e:
            logger.error(f"Something went wrong: {e}")
            print(f"\nError: {e}")
            print("Please check your API key and try again.\n")
