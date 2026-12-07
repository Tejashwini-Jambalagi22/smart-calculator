# Smart Calculator

A web calculator with three tools: scientific calculator, area calculator and scale calculator.

**Backend:** Python, Flask (REST API)
**Frontend:** HTML, CSS, JavaScript (fetch API)

## Features
- Scientific: + - × ÷ ^, sin, cos, tan, log, ln, sqrt, factorial, π, e, degree/radian toggle, history
- Area: square, rectangle, triangle, circle, trapezoid, parallelogram (shows the formula)
- Scale: drawing length to real length and back, unit conversion, area scale factor
- Expressions are parsed safely with Python's `ast` module (no `eval`)

## Run locally
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /api/scientific | Evaluate an expression |
| POST | /api/area | Area of a shape |
| POST | /api/scale | Scale conversion |
| GET | /api/shapes | List of shapes and their fields |

## Project structure
```
smart-calculator/
├── app.py
├── requirements.txt
├── templates/index.html
└── static/
    ├── style.css
    └── script.js
```
