import fitz
from services.utils import timed


@timed()
def extract_resume_text(pdf_path: str) -> str:
    text = ""

    try:
        doc = fitz.open(pdf_path)

        for page in doc:
            text += page.get_text()

        doc.close()

        return text

    except Exception as e:
        print(f"PDF Error: {e}")
        return ""