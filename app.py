import ast
import math
import operator

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# ---------- Scientific calculator (safe expression evaluator) ----------
BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
}
UNARY_OPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}
CONSTANTS = {"pi": math.pi, "e": math.e}


def make_functions(degrees):
    to_rad = math.radians if degrees else (lambda x: x)
    return {
        "sin": lambda x: math.sin(to_rad(x)),
        "cos": lambda x: math.cos(to_rad(x)),
        "tan": lambda x: math.tan(to_rad(x)),
        "sqrt": math.sqrt,
        "log": math.log10,
        "ln": math.log,
        "abs": abs,
        "factorial": lambda x: math.factorial(int(x)) if 0 <= x <= 170 and x == int(x)
        else (_ for _ in ()).throw(ValueError("factorial needs a whole number from 0 to 170")),
    }


def evaluate(expr, degrees=True):
    functions = make_functions(degrees)

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in CONSTANTS:
            return CONSTANTS[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("exponent is too large")
            return BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
            return UNARY_OPS[type(node.op)](walk(node.operand))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in functions and len(node.args) == 1):
            return functions[node.func.id](walk(node.args[0]))
        raise ValueError("unsupported expression")

    cleaned = expr.replace("^", "**").replace("×", "*").replace("÷", "/").replace("π", "pi")
    return walk(ast.parse(cleaned, mode="eval"))


# ---------- Area calculator ----------
SHAPES = {
    "square": {"label": "Square", "fields": ["side"],
               "formula": "side × side", "fn": lambda v: v["side"] ** 2},
    "rectangle": {"label": "Rectangle", "fields": ["length", "breadth"],
                  "formula": "length × breadth", "fn": lambda v: v["length"] * v["breadth"]},
    "triangle": {"label": "Triangle", "fields": ["base", "height"],
                 "formula": "½ × base × height", "fn": lambda v: 0.5 * v["base"] * v["height"]},
    "circle": {"label": "Circle", "fields": ["radius"],
               "formula": "π × radius²", "fn": lambda v: math.pi * v["radius"] ** 2},
    "trapezoid": {"label": "Trapezoid", "fields": ["a", "b", "height"],
                  "formula": "½ × (a + b) × height",
                  "fn": lambda v: 0.5 * (v["a"] + v["b"]) * v["height"]},
    "parallelogram": {"label": "Parallelogram", "fields": ["base", "height"],
                      "formula": "base × height", "fn": lambda v: v["base"] * v["height"]},
}

# ---------- Scale calculator ----------
UNITS_IN_METERS = {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000, "inch": 0.0254, "ft": 0.3048}


def fail(message, code=400):
    return jsonify({"error": message}), code


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/shapes")
def shapes():
    return jsonify({k: {"label": s["label"], "fields": s["fields"], "formula": s["formula"]}
                    for k, s in SHAPES.items()})


@app.route("/api/scientific", methods=["POST"])
def scientific():
    data = request.get_json(silent=True) or {}
    expr = str(data.get("expression", "")).strip()
    if not expr:
        return fail("Enter an expression, for example sin(30) + 2^3")
    try:
        result = evaluate(expr, degrees=data.get("mode", "deg") == "deg")
    except ZeroDivisionError:
        return fail("Cannot divide by zero")
    except (ValueError, SyntaxError, OverflowError, TypeError):
        return fail("Check the expression. Use numbers, + - × ÷ ^, sin, cos, tan, sqrt, log, ln, factorial.")
    return jsonify({"result": round(result, 10) if isinstance(result, float) else result})


@app.route("/api/area", methods=["POST"])
def area():
    data = request.get_json(silent=True) or {}
    shape = SHAPES.get(data.get("shape"))
    if not shape:
        return fail("Choose a shape")
    try:
        values = {f: float(data["values"][f]) for f in shape["fields"]}
    except (KeyError, TypeError, ValueError):
        return fail("Fill in every measurement with a number")
    if any(v <= 0 for v in values.values()):
        return fail("Measurements must be greater than zero")
    return jsonify({"area": round(shape["fn"](values), 4), "formula": shape["formula"]})


@app.route("/api/scale", methods=["POST"])
def scale():
    data = request.get_json(silent=True) or {}
    try:
        ratio = float(data["ratio"])
        value = float(data["value"])
        from_unit, to_unit = data["from_unit"], data["to_unit"]
        direction = data["direction"]
        if from_unit not in UNITS_IN_METERS or to_unit not in UNITS_IN_METERS:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return fail("Fill in the scale, the length and both units")
    if ratio <= 0 or value < 0:
        return fail("Scale must be greater than zero and length cannot be negative")
    meters = value * UNITS_IN_METERS[from_unit]
    meters = meters * ratio if direction == "to_real" else meters / ratio
    return jsonify({
        "result": round(meters / UNITS_IN_METERS[to_unit], 6),
        "area_factor": ratio ** 2,
    })


if __name__ == "__main__":
    app.run(debug=True)
