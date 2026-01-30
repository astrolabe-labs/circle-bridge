# Contributing to Circle Bridge

Thanks for your interest in contributing to Circle Bridge.

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/astrolabe-labs/circle-bridge.git
   cd circle-bridge
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

## Running Tests

```bash
pytest tests/
```

With coverage:
```bash
pytest --cov=circle_bridge tests/
```

## Code Style

We use:
- **Black** for formatting
- **Ruff** for linting
- **MyPy** for type checking

Run all checks:
```bash
black circle_bridge tests
ruff check circle_bridge tests
mypy circle_bridge
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Run tests and linting
5. Commit with a clear message
6. Push to your fork
7. Open a pull request

## Commit Messages

Use clear, descriptive commit messages:
- `feat: add message filtering by timestamp`
- `fix: handle empty inbox response`
- `docs: update self-hosting guide`
- `test: add broadcast error handling tests`

## Reporting Issues

When reporting issues, please include:
- Python version
- Circle Bridge version
- Steps to reproduce
- Expected vs actual behavior
- Any error messages

## Questions?

Open an issue with the `question` label.
