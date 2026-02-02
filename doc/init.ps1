
# 1. Navigate to project folder
cd c:\Users\agust\dev\amz-processor

# 2. Install uv (if not installed) - via scoop
scoop install uv

# 3. Initialize Python project (already done)
uv init --name amz-processor --lib

# 4. Pin Python version (uv manages this)
uv python pin 3.12

# 5. Add dependencies
uv add pandas orjson ftfy unidecode scikit-learn yake spacy ollama typer pydantic pydantic-settings rich tqdm

# 6. Add dev dependencies
uv add --dev pytest pytest-cov ruff mypy pandas-stubs

# 7. Download spaCy model
uv pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_md-3.8.0/en_core_web_md-3.8.0-py3-none-any.whl

# 8. Install Ollama (separate - via scoop)
scoop install ollama

# 9. Pull an LLM model
ollama pull llama3.2:3b

# 10. Create folder structure
mkdir src\amz_processor\loaders, src\amz_processor\cleaners, src\amz_processor\shorteners, src\amz_processor\exporters, data\input, data\output, tests\fixtures