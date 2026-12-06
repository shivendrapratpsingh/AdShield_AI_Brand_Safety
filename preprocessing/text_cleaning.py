"""
Clean raw OCR output before analysis.

OCR text from posters has broken lines, words hyphenated across lines, curly
quotes and digits misread as letters (for example "1OO%"). The analysis
engines work best on tidy text.
"""
import re
import unicodedata

_QUOTES = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'",
    "“": '"', "”": '"', "„": '"',
    "–": "-", "—": "-", "−": "-",
    " ": " ",
}

# A token made only of digits and the letter O, with at least one digit,
# optionally ending in % (e.g. "1OO%", "5O", "2O24").
_NUMBER_WITH_O = re.compile(r"\b(?=[\dOo]*\d)[\dOo]+(?=%|\b)")


def _fix_number_ocr(text: str) -> str:
    return _NUMBER_WITH_O.sub(lambda m: m.group(0).replace("O", "0").replace("o", "0"), text)


def clean_segments(text: str):
    """
    Return the OCR text as a list of clean segments: one per sentence, with
    poster lines that are not sentence ends kept together.
    """
    if not text:
        return []

    # Unicode compatibility forms (ligatures, full-width chars) -> plain chars
    text = unicodedata.normalize("NFKC", text)
    for bad, good in _QUOTES.items():
        text = text.replace(bad, good)

    # Drop control / non-printable characters except line breaks
    text = "".join(ch for ch in text if ch.isprintable() or ch == "\n")

    # Re-join words hyphenated across a line break: "guaran-\nteed" -> "guaranteed"
    text = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1\2", text)

    text = _fix_number_ocr(text)

    # Join poster lines with spaces (headlines often wrap mid-phrase)
    text = re.sub(r"\s+", " ", text)

    # Collapse punctuation runs: "!!!" -> "!", and remove space before punctuation
    text = re.sub(r"([!?.])\1+", r"\1", text)
    text = re.sub(r"\s+([,.!?;:])", r"\1", text)
    text = text.strip()

    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def clean_text(text: str) -> str:
    """Return OCR text normalised into a single clean line."""
    return " ".join(clean_segments(text))


def split_sentences(text: str):
    """Split already-clean text into sentences (keeps ending punctuation)."""
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
