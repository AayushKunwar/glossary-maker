# Book Glossary Maker

Extract word definitions from EPUB and PDF books using WordNet dictionary. Works offline.

## Features

- **Multiple formats**: Supports EPUB and PDF files
- **Offline dictionary**: Uses WordNet (155K+ words) - no internet after setup
- **Smart matching**: Handles plurals, verb tenses, and inflections
  - `dogs` → finds `dog`
  - `running` → finds `run`
  - `jumped` → finds `jump`
- **Filters common words**: Skips NLTK's stopwords list (~179 words) and words < 4 letters
- **Order preserved**: Words appear in the order first encountered in the book
- **Deduplication**: Same word only appears once
- **Markdown output**: Human-readable glossary

## Setup

```bash
# 1. Clone or navigate to the project
cd glossary_maker

# 2. Create virtual environment (keeps dependencies isolated)
python -m venv venv

# 3. Activate the environment
source venv/bin/activate

# 4. Install dependencies from pyproject.toml
pip install -e .

# 5. First run - script auto-downloads WordNet data
glossary-maker --help
```

**What each step does:**

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `cd glossary_maker` | Navigate to project folder |
| 2 | `python -m venv venv` | Creates isolated Python environment |
| 3 | `source venv/bin/activate` | Switches to that environment |
| 4 | `pip install -e .` | Installs nltk, pymupdf, ebooklib from pyproject.toml |
| 5 | `glossary-maker --help` | First run downloads WordNet data |

## Usage

```bash
# Basic usage
glossary-maker book.pdf

# Specify output file
glossary-maker book.epub -o my_glossary.md
```

## Output Format

```markdown
# Glossary: book.pdf

*Generated from book text | 150 words*

---

- **the**: **article**: a determined thing
- **quick**: **noun**: any area of the body that is highly sensitive to pain
- **brown**: **noun**: an orange of low brightness and saturation
- **fox**: **noun**: alert carnivorous mammal with pointed muzzle and ears
- **jumps**: **noun**: a sudden and decisive increase
- **over**: **noun**: (cricket) the division of play during which six balls are bowled
```

## Requirements

- Python 3.8+
- nltk (WordNet dictionary)
- pymupdf (PDF extraction)
- ebooklib (EPUB extraction)

## Troubleshooting

**"nltk_data not found" on first run:**
```bash
python -c "import nltk; nltk.download('wordnet'); nltk.download('omw-1.4')"
```

**PDF text not extracting:**
Some scanned PDFs contain images instead of text. Try a different PDF or OCR it first.
