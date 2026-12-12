
import ast
import operator
import math
from datetime import datetime

from mcp.server.fastmcp import FastMCP


# ==========================================
# 1. INITIALIZE MCP SERVER
# ==========================================

mcp = FastMCP("MCP AI Assistant")


# ==========================================
# 2. SAFE CALCULATOR
# ==========================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_calculate(expression: str):

    if not expression or len(expression) > 200:
        raise ValueError("Expression is empty or too long.")

    def evaluate(node):

        if isinstance(node, ast.Constant):

            if type(node.value) in (int, float):
                return node.value

            raise ValueError("Only numbers are allowed.")

        if isinstance(node, ast.BinOp):

            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow):

                if abs(right) > 10:
                    raise ValueError("Exponent is too large.")

                if abs(left) > 1000000:
                    raise ValueError("Base is too large.")

            result = operation(left, right)

            if isinstance(result, complex):
                raise ValueError("Complex numbers are not supported.")

            if isinstance(result, (int, float)):
                if abs(result) > 1e100:
                    raise ValueError("Result is too large.")

                if isinstance(result, float) and not math.isfinite(result):
                    raise ValueError("Invalid numeric result.")

            return result

        if isinstance(node, ast.UnaryOp):

            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator.")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid mathematical expression.")

    tree = ast.parse(expression, mode="eval")

    return evaluate(tree.body)


# ==========================================
# 3. CALCULATOR TOOL
# ==========================================

@mcp.tool()
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions safely.

    Examples:
    25 * 4
    100 / 5
    2 ** 3
    """

    try:

        result = safe_calculate(expression)

        return f"Calculation result: {result}"

    except Exception as error:

        return f"Calculation error: {error}"


# ==========================================
# 4. CURRENT DATE AND TIME TOOL
# ==========================================

@mcp.tool()
def get_current_datetime() -> str:
    """
    Get the current local date and time.
    """

    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y, %I:%M:%S %p %Z"
    )


# ==========================================
# 5. WORD COUNTER TOOL
# ==========================================

@mcp.tool()
def word_counter(text: str) -> str:
    """
    Count words, characters, and sentences.
    """

    words = len(text.split())

    characters = len(text)

    sentences = sum(
        text.count(mark)
        for mark in [".", "!", "?"]
    )

    return (
        f"Words: {words}\n"
        f"Characters: {characters}\n"
        f"Sentences: {sentences}"
    )


# ==========================================
# 6. START MCP SERVER
# ==========================================

if __name__ == "__main__":

    mcp.run(transport="stdio")
