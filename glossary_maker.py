#!/usr/bin/env python3
"""Book Glossary Maker - Extract word definitions from books using WordNet."""

import argparse
import re
import sys

import os
import nltk

nltk.data.path.append(os.path.join(os.path.dirname(__file__), "nltk_data"))

for resource in ["wordnet", "omw-1.4", "stopwords"]:
    try:
        nltk.data.find(f"corpora/{resource}")
    except LookupError:
        print(f"Downloading {resource}...")
        nltk.download(resource, quiet=True)

from nltk.corpus import wordnet
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import fitz
import ebooklib
from ebooklib import epub

lemmatizer = WordNetLemmatizer()
STOPWORDS = set(stopwords.words("english"))


def extract_text_from_epub(epub_path: str) -> str:
    """Extract all text from an EPUB file."""
    book = epub.read_epub(epub_path)
    text_parts = []

    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            content = item.get_content()
            if content:
                text_parts.append(content.decode("utf-8", errors="ignore"))

    text = " ".join(text_parts)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF file."""
    text_parts = []
    doc = fitz.open(pdf_path)

    for page in doc:
        text_parts.append(page.get_text())

    doc.close()
    return "\n".join(text_parts)


def extract_text(file_path: str) -> str:
    """Extract text from file based on extension."""
    ext = file_path.lower().split(".")[-1]

    if ext == "pdf":
        return extract_text_from_pdf(file_path)
    elif ext in ("epub", "mobi", "azw"):
        return extract_text_from_epub(file_path)
    else:
        print(f"Error: Unsupported file format '{ext}'")
        sys.exit(1)


def get_words(text: str) -> list[str]:
    """Extract unique words from text, preserving order of first encounter."""
    words = re.findall(r"[a-zA-Z']+", text.lower())
    seen = set()
    unique = []
    for w in words:
        if w not in seen:
            seen.add(w)
            unique.append(w)
    return unique


def find_definition(word: str) -> tuple[str, str] | None:
    """Look up word in WordNet with fuzzy matching for inflections."""
    word_lower = word.lower()

    synsets = wordnet.synsets(word_lower)
    if synsets:
        best = synsets[0]
        pos = best.pos()
        pos_map = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
        pos_label = pos_map.get(pos, "word")
        return (word_lower, f"**{pos_label}**: {best.definition()}")

    lemma_names = [lemma.name().lower() for lemma in wordnet.lemmas(word_lower)]
    for name in lemma_names[:3]:
        synsets = wordnet.synsets(name)
        if synsets:
            best = synsets[0]
            pos = best.pos()
            pos_map = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
            pos_label = pos_map.get(pos, "word")
            return (name, f"**{pos_label}**: {best.definition()}")

    lemma = lemmatizer.lemmatize(word_lower, "v")
    if lemma != word_lower:
        synsets = wordnet.synsets(lemma)
        if synsets:
            best = synsets[0]
            pos = best.pos()
            pos_map = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
            pos_label = pos_map.get(pos, "word")
            return (lemma, f"**{pos_label}** (from {word_lower}): {best.definition()}")

    lemma = lemmatizer.lemmatize(word_lower, "n")
    if lemma != word_lower:
        synsets = wordnet.synsets(lemma)
        if synsets:
            best = synsets[0]
            pos = best.pos()
            pos_map = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
            pos_label = pos_map.get(pos, "word")
            return (lemma, f"**{pos_label}** (from {word_lower}): {best.definition()}")

    return None


def generate_glossary(file_path: str, output_path: str):
    """Generate a markdown glossary from a book file."""
    print(f"Extracting text from {file_path}...")
    text = extract_text(file_path)
    print(f"Extracted {len(text):,} characters")

    print("Finding words...")
    words = get_words(text)
    print(f"Found {len(words):,} unique words")

    glossary = {}

    for word in words:
        if len(word) < 4:
            continue
        if word in STOPWORDS:
            continue

        result = find_definition(word)
        if result:
            dict_word, definition = result
            if dict_word not in glossary:
                glossary[dict_word] = definition

    print(f"Found definitions for {len(glossary)} words")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"# Glossary: {file_path}\n\n")
        f.write(f"*Generated from book text | {len(glossary)} words*\n\n")
        f.write("---\n\n")

        for word, definition in glossary.items():
            f.write(f"- **{word}**: {definition}\n")

    print(f"Glossary saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate glossary from books using WordNet"
    )
    parser.add_argument("book", help="Path to the book file (EPUB or PDF)")
    parser.add_argument(
        "-o", "--output", default="glossary.md", help="Output file path"
    )

    args = parser.parse_args()
    generate_glossary(args.book, args.output)


if __name__ == "__main__":
    main()
