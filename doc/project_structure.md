
```
amz-processor/
├── .mise.toml              # Python version management
├── pyproject.toml          # Project config, dependencies, build
├── uv.lock                  # Locked dependencies (auto-generated)
├── .python-version          # Python version (fallback)
├── .gitignore
├── README.md
│
├── src/
│   └── amz_processor/
│       ├── __init__.py
│       ├── cli.py           # Command-line interface
│       ├── config.py        # Configuration management
│       │
│       ├── loaders/
│       │   ├── __init__.py
│       │   └── json_loader.py    # Load Amazon JSON files
│       │
│       ├── cleaners/
│       │   ├── __init__.py
│       │   ├── base.py           # Abstract base cleaner
│       │   ├── regex_cleaner.py  # Step 1: Basic regex cleanup
│       │   └── normalize.py      # Unicode, whitespace normalization
│       │
│       ├── shorteners/
│       │   ├── __init__.py
│       │   ├── base.py           # Abstract base shortener
│       │   ├── statistical.py    # TF-IDF, keyword extraction
│       │   ├── nlp.py            # spaCy NER, noun extraction
│       │   └── llm.py            # Local LLM (Ollama)
│       │
│       ├── exporters/
│       │   ├── __init__.py
│       │   └── csv_exporter.py   # Export comparison results
│       │
│       └── pipeline.py           # Orchestrates the full flow
│
├── data/
│   ├── input/               # Place JSON files here
│   └── output/              # Generated CSVs
│
├── tests/
│   ├── __init__.py
│   ├── test_cleaners.py
│   ├── test_shorteners.py
│   └── fixtures/            # Sample test data
│
└── scripts/
    └── download_models.py   # Download spaCy/LLM models
```