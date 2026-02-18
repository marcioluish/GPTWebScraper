"""
GPTWebScraper: Gradio UI for company brochure generation.
"""
import os
import tempfile
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
from fpdf import FPDF
from markdown_it import MarkdownIt

import brochure

load_dotenv(override=True)

_BUTTON_LABEL = "Generate Brochure"


def _markdown_to_pdf(markdown_text: str, company_name: str) -> str:
    """Convert markdown brochure to a PDF file, return the temp file path."""
    md = MarkdownIt("commonmark", {"breaks": True, "html": True})
    html = md.render(markdown_text)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.write_html(html)

    safe_name = company_name.replace(" ", "_")
    tmp = tempfile.NamedTemporaryFile(
        delete=False, suffix=".pdf", prefix=f"{safe_name}_brochure_"
    )
    pdf.output(tmp.name)
    tmp.close()
    return tmp.name


def generate_brochure(company_name: str, url: str):
    """Generator that streams brochure markdown, disables the button, then produces a PDF."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or len(api_key) < 10:
        yield (
            "Error: Set OPENAI_API_KEY in your environment (or .env file).",
            gr.Button(_BUTTON_LABEL, interactive=True),
            gr.File(visible=False),
        )
        return
    if not (company_name or "").strip():
        yield (
            "Error: Enter a company name.",
            gr.Button(_BUTTON_LABEL, interactive=True),
            gr.File(visible=False),
        )
        return
    if not (url or "").strip():
        yield (
            "Error: Enter a company URL.",
            gr.Button(_BUTTON_LABEL, interactive=True),
            gr.File(visible=False),
        )
        return

    yield (
        "Scraping website and selecting relevant pages...",
        gr.Button("Generating...", interactive=False),
        gr.File(visible=False),
    )

    client = OpenAI()
    final_text = ""
    try:
        for chunk in brochure.stream_brochure(
            company_name.strip(), url.strip(), client
        ):
            final_text = chunk
            yield (
                chunk,
                gr.Button("Generating...", interactive=False),
                gr.File(visible=False),
            )
    except Exception as e:
        yield (
            f"Error generating brochure: {e}",
            gr.Button(_BUTTON_LABEL, interactive=True),
            gr.File(visible=False),
        )
        return

    pdf_path = _markdown_to_pdf(final_text, company_name.strip())
    yield (
        final_text,
        gr.Button(_BUTTON_LABEL, interactive=True),
        gr.File(value=pdf_path, visible=True),
    )


def create_ui():
    with gr.Blocks(title="GPTWebScraper - Company Brochure") as app:
        gr.Markdown(
            """
            # GPTWebScraper
            ### Generate a company brochure from a website

            Enter a company name and their primary website URL. The app will scrape relevant pages
            (About, Careers, etc.) and use GPT to generate a short brochure for prospective customers,
            investors, and recruits.
            """
        )
        with gr.Row():
            company_name = gr.Textbox(
                label="Company name",
                placeholder="e.g. Hugging Face",
            )
            url = gr.Textbox(
                label="Company URL",
                placeholder="https://huggingface.co",
            )
        btn = gr.Button(_BUTTON_LABEL, variant="primary")
        output = gr.Markdown(label="Brochure")
        pdf_download = gr.File(label="Download Brochure (PDF)", visible=False)
        btn.click(
            fn=generate_brochure,
            inputs=[company_name, url],
            outputs=[output, btn, pdf_download],
        )
    return app


if __name__ == "__main__":
    app = create_ui()
    app.launch(server_name="0.0.0.0", server_port=7860)
