# List recipes.
default:
    @just --list

# Run the test suite.
test *args:
    uv run -m pytest {{ args }}

# Run tests against every supported Python/Django pair, like CI.
tox:
    uvx --with tox-uv tox

# Check types.
typecheck:
    uv run mypy src

# Check code style without changing files.
lint:
    uv run ruff check src tests
    uv run ruff format --check src tests

# Format code.
fmt:
    uv run ruff check --fix src tests
    uv run ruff format src tests

# Run every check, as before a commit.
check: lint typecheck test

# Build the wheel and sdist into dist/.
build:
    uv build

static := "src/charsleft_widget/static/charsleft_widget"

# Rebuild the minified JS and CSS (needs the minify CLI: https://github.com/tdewolff/minify).
minify:
    minify -o {{ static }}/js/charsleft.min.js {{ static }}/js/charsleft.js
    minify -o {{ static }}/css/charsleft.min.css {{ static }}/css/charsleft.css

# Compile the TypeScript source to js/charsleft.js, then minify (needs tsc: https://www.typescriptlang.org).
tsc:
    tsc -p .
    just minify

# Remove build artifacts and caches.
clean:
    rm -rf dist .pytest_cache .mypy_cache .ruff_cache .tox
    find . -name __pycache__ -type d -prune -exec rm -rf {} +
