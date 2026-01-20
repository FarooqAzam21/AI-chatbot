def calc(expr: str) -> str:
    """Safe calculator (eval na karo). Simple +,-,*,/ handle."""
    import re, operator
    tokens = re.findall(r"\d+\.?\d*|[+\-*/]", expr.replace(" ", ""))
    if not tokens: return "Empty expression."
    ops = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
    # very naive left-to-right (demo)
    try:
        val = float(tokens[0])
        i = 1
        while i < len(tokens)-1:
            op = tokens[i]; num = float(tokens[i+1])
            if op not in ops: return "Unsupported operator."
            val = ops[op](val, num)
            i += 2
        return f"Answer: {val}"
    except Exception as e:
        return f"Calc error: {e}"
