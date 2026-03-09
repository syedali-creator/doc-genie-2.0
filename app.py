import gradio as gr
import ast
import black
import autopep8
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import tempfile
import os

# -----------------------------
# Code Analysis
# -----------------------------
def analyze_code(code):
    try:
        tree = ast.parse(code)
        functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        report = f"""
Code Analysis Report

Functions Found:
{functions if functions else "None"}

Classes Found:
{classes if classes else "None"}

Lines of Code: {len(code.splitlines())}
"""
        return report

    except Exception as e:
        return f"Error analyzing code: {e}"

# -----------------------------
# Format Code
# -----------------------------
def format_code(code):
    try:
        formatted = black.format_str(code, mode=black.FileMode())
    except:
        formatted = autopep8.fix_code(code)
    return formatted

# -----------------------------
# Generate Documentation
# -----------------------------
def generate_docs(code):
    try:
        tree = ast.parse(code)

        docs = "Project Documentation\n\n"

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                docs += f"Function: {node.name}\n"
                docs += f"Arguments: {[arg.arg for arg in node.args.args]}\n\n"

            if isinstance(node, ast.ClassDef):
                docs += f"Class: {node.name}\n\n"

        return docs

    except Exception as e:
        return f"Documentation error: {e}"

# -----------------------------
# Create PDF
# -----------------------------
def create_pdf(text):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    c = canvas.Canvas(tmp.name, pagesize=letter)

    y = 750
    for line in text.split("\n"):
        c.drawString(50, y, line)
        y -= 15
        if y < 50:
            c.showPage()
            y = 750

    c.save()
    return tmp.name

# -----------------------------
# Full Pipeline
# -----------------------------
def process(code):
    analysis = analyze_code(code)
    formatted = format_code(code)
    docs = generate_docs(code)

    pdf = create_pdf(docs)

    return analysis, formatted, docs, pdf

# -----------------------------
# UI
# -----------------------------
with gr.Blocks(title="Doc-Genie AI") as demo:

    gr.Markdown("# 🤖 Doc-Genie")
    gr.Markdown("Automatic Python Code Analyzer & Documentation Generator")

    code_input = gr.Code(language="python")

    run_btn = gr.Button("Generate")

    analysis_output = gr.Textbox(label="Code Analysis")
    formatted_output = gr.Code(label="Formatted Code", language="python")
    docs_output = gr.Textbox(label="Generated Documentation")

    pdf_output = gr.File(label="Download Documentation PDF")

    run_btn.click(
        process,
        inputs=code_input,
        outputs=[analysis_output, formatted_output, docs_output, pdf_output]
    )

demo.launch()