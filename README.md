# amz-processor

**Amazon Order Item Name Shortener** — A Python tool to semantically shorten verbose Amazon product names using multiple strategies, enabling comparison of different approaches.

## Overview

Amazon product names are often extremely long and contain redundant information (SKUs, dimensions, pack sizes, marketing text). This tool processes Amazon order JSON files and generates shortened, readable product names using three different strategies:

1. **Statistical** — Keyword extraction using YAKE and TF-IDF
2. **NLP** — Linguistic analysis using spaCy (noun chunks, named entities)
3. **Local LLM** — Semantic summarization using Ollama (private, no API costs)

The output is a CSV comparing all strategies side-by-side, so you can evaluate which approach works best for your use case.

---

## Shortening Strategies

### Pre-processing: Regex Cleanup

Before semantic processing, product names are cleaned using regex patterns to remove noise:

- SKU/Model numbers: `B07XYZ123`, `ASIN: B00ABC`
- Pack quantities: `24-pack`, `100 count`, `3 pcs`
- Dimensions: `12 x 8 x 4 inches`, `30cm x 20cm`
- Weight/Volume: `16 oz`, `500ml`, `2.5 lbs`
- Parenthetical info: `(Pack of 6)`, `(Black/Silver)`
- Unicode normalization and encoding fixes

### Strategy 1: Statistical (YAKE + TF-IDF)

**Approach**: Extract the most important keywords mathematically without ML models.

- **YAKE** (Yet Another Keyword Extractor): Unsupervised, works well on short text, position-aware
- **TF-IDF**: Identifies terms that are important within a document relative to the corpus

**Pros**: Fast, offline, no training needed  
**Cons**: May produce keyword-like output rather than natural sentences

### Strategy 2: NLP (spaCy)

**Approach**: Use linguistic analysis to extract meaningful phrases.

- Named Entity Recognition (brands, products)
- Noun chunk extraction (core product descriptions)
- Part-of-speech tagging (prioritize nouns and adjectives)

**Pros**: Linguistically aware, preserves grammar  
**Cons**: May miss domain-specific terms

### Strategy 3: Local LLM (Ollama)

**Approach**: Use a local large language model for human-like summarization.

- Runs entirely on your machine (private, no API costs)
- Uses models like `llama3.2:3b`, `mistral`, or `phi3`
- Prompt-based shortening with context awareness

**Pros**: Best semantic understanding, natural output  
**Cons**: Slower, requires Ollama installation

---

## Project Structure

```
amz-processor/
├── pyproject.toml          # Project config, dependencies, scripts
├── uv.lock                  # Locked dependencies (commit this!)
├── .python-version          # Python version pin
├── README.md
│
├── src/
│   ├── cli.py               # CLI entry point (Typer app)
│   │
│   ├── loaders/             # JSON file loading
│   ├── cleaners/            # Regex cleanup, normalization
│   ├── shorteners/          # Statistical, NLP, LLM strategies
│   └── exporters/           # CSV output
│
├── data/
│   ├── input/               # Place Amazon JSON files here
│   └── output/              # Generated CSV results
│
└── tests/                   # Unit tests
```

---

## Setup

### Prerequisites

- **Windows/macOS/Linux**
- **uv** (fast Python package manager)
- **Ollama** (for LLM strategy, optional)

### Installation

```powershell
# 1. Install uv (if not installed)
scoop install uv          # Windows (via Scoop)
# or: curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS/Linux

# 2. Clone and enter project
cd c:\Users\agust\dev\amz-processor

# 3. Pin Python version
uv python pin 3.12

# 4. Install dependencies (creates venv automatically)
uv sync

# 5. Install project in editable mode (enables CLI)
uv pip install -e .

# 6. Download spaCy model
uv pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_md-3.8.0/en_core_web_md-3.8.0-py3-none-any.whl

# 7. (Optional) Install Ollama for LLM strategy
scoop install ollama
ollama pull llama3.2:3b
```

---

## Usage

### CLI Commands

```powershell
# Run the processor
uv run amzp <input_dir> <output_csv> [OPTIONS]

# Example
uv run amzp data/input data/output/results.csv

# With options
uv run amzp data/input data/output/results.csv --strategies all --max-workers 4

# Help
uv run amzp --help
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--strategies` | `all` | Strategies to use: `all`, `regex`, `statistical`, `nlp`, `llm` |
| `--max-workers` | `4` | Number of parallel workers |

---

## Output Format

The generated CSV contains:

| Column | Description |
|--------|-------------|
| `order_id` | Amazon order ID |
| `original_name` | Original product name |
| `cleaned_name` | After regex cleanup |
| `short_statistical` | YAKE/TF-IDF result |
| `short_nlp` | spaCy result |
| `short_llm` | Ollama result |
| `char_reduction_pct` | Percentage of characters reduced |

---

## Dependencies

| Package | Purpose |
|---------|---------|
| **pandas** | Data manipulation, CSV export |
| **orjson** | Fast JSON parsing |
| **ftfy** | Fix text encoding issues |
| **unidecode** | Unicode to ASCII conversion |
| **scikit-learn** | TF-IDF feature extraction |
| **yake** | Keyword extraction |
| **spacy** | NLP pipeline (NER, noun chunks) |
| **ollama** | Local LLM client |
| **typer** | CLI framework |
| **pydantic** | Data validation |
| **pydantic-settings** | Configuration management |
| **rich** | Beautiful terminal output |
| **tqdm** | Progress bars |

---

## Development

```powershell
# Run tests
uv run pytest

# Lint and format
uv run ruff check --fix .
uv run ruff format .

# Type check
uv run mypy src/
```

---



## License

MIT
