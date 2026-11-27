
import re
from io import BytesIO
from itertools import combinations
from pypdf import PdfReader


def extract_pdf_text(uploaded_file):
    reader = PdfReader(BytesIO(uploaded_file.getvalue()))

    pages = []

    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)

    return "\n".join(pages)


def detect_chapters(text):

    pattern = re.compile(
        r"(?im)^\s*(?:chapter|unit|module)\s+"
        r"(?:\d+|[ivxlcdm]+)\b[^\n]*"
    )

    matches = list(pattern.finditer(text))

    chapters = {}

    if not matches:
        chapters["Full Document"] = text
        return chapters

    for index, match in enumerate(matches):

        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        chapter_text = text[start:end].strip()
        chapter_name = match.group().strip()

        chapters[chapter_name] = chapter_text

    # Store all individual chapters
    individual_chapters = dict(chapters)

    # Add every possible pair of chapters
    chapter_items = list(individual_chapters.items())

    for pair in combinations(chapter_items, 2):

        first_name, first_text = pair[0]
        second_name, second_text = pair[1]

        combination_name = f"{first_name} + {second_name}"

        chapters[combination_name] = (
            first_text + "\n\n" + second_text
        )

    # Add the entire document
    chapters["Full Document"] = text

    return chapters
