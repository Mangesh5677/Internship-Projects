def calculate(expression: str):

    try:
        allowed_chars = "0123456789+-*/(). "

        if not all(char in allowed_chars for char in expression):
            return "Invalid mathematical expression"

        result = eval(expression, {"__builtins__": {}}, {})

        return str(result)

    except Exception:
        return "Calculation error"