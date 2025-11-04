# Development Guide

## Setup Development Environment

### 1. Initial Setup

```bash
# Clone repository
git clone https://github.com/Utgast/Eleutheria.git
cd Eleutheria

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install with development dependencies
pip install -e ".[dev,test,docs]"

# Install pre-commit hooks
pre-commit install
```

### 2. Verify Setup

```bash
# Run quick check
make quick-check

# Or manually:
pytest
black --check .
flake8 .
```

## Development Workflow

### Daily Development

1. **Start new feature**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Make changes and test frequently**
   ```bash
   # Run relevant tests
   pytest tests/test_my_module.py -v
   
   # Format code automatically
   make format
   ```

3. **Before committing**
   ```bash
   # Quick validation
   make quick-check
   
   # Or run pre-commit manually
   pre-commit run --all-files
   ```

4. **Commit changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   # Pre-commit hooks run automatically
   ```

5. **Before pushing**
   ```bash
   # Full validation
   make full-check
   
   # Push if all checks pass
   git push origin feature/my-feature
   ```

### Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation only
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks
- `ci:` CI/CD changes
- `perf:` Performance improvements

### Code Quality Standards

#### Code Formatting
- Line length: 100 characters
- Use Black for auto-formatting
- Use isort for import sorting

#### Type Hints
- Add type hints to all function signatures
- Use `from typing import` for complex types
- Example:
  ```python
  def calculate_distance(p1: np.ndarray, p2: np.ndarray) -> float:
      """Calculate Euclidean distance between two points."""
      return float(np.linalg.norm(p2 - p1))
  ```

#### Documentation
- Add docstrings to all public functions/classes
- Use Google-style docstrings
- Example:
  ```python
  def vector_normalize(v: np.ndarray) -> np.ndarray:
      """Normalize a vector to unit length.
      
      Args:
          v: Input vector of any dimension.
          
      Returns:
          Normalized vector with magnitude 1.
          
      Raises:
          ValueError: If vector has zero magnitude.
      """
      magnitude = np.linalg.norm(v)
      if magnitude == 0:
          raise ValueError("Cannot normalize zero vector")
      return v / magnitude
  ```

#### Testing
- Write tests for all new features
- Aim for >80% code coverage
- Use pytest fixtures for reusable test data
- Example:
  ```python
  def test_vector_normalize():
      """Test vector normalization."""
      v = np.array([3.0, 4.0])
      result = vector_normalize(v)
      assert np.linalg.norm(result) == pytest.approx(1.0)
  ```

## Testing Guide

### Running Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_vectors.py

# Specific test
pytest tests/test_vectors.py::test_vector_addition

# With coverage
pytest --cov --cov-report=html

# Fast tests only
pytest -m "not slow"

# Integration tests only
pytest -m integration
```

### Writing Tests

#### Test Structure
```python
class TestFeature:
    """Test cases for Feature."""
    
    def test_basic_operation(self):
        """Test basic operation."""
        # Arrange
        input_data = create_test_data()
        
        # Act
        result = perform_operation(input_data)
        
        # Assert
        assert result == expected
```

#### Using Fixtures
```python
@pytest.fixture
def sample_data():
    """Provide sample data for tests."""
    return {"key": "value"}

def test_with_fixture(sample_data):
    """Test using fixture."""
    assert "key" in sample_data
```

#### Parametrized Tests
```python
@pytest.mark.parametrize("input,expected", [
    (1, 2),
    (2, 4),
    (3, 6),
])
def test_double(input, expected):
    """Test doubling function."""
    assert double(input) == expected
```

## Project Structure

### Module Organization

```
eleutheria/
├── __init__.py           # Package initialization
├── core/                 # Core functionality
│   ├── __init__.py
│   ├── vectors.py       # Vector operations
│   └── geometry.py      # Geometric calculations
├── io/                  # Input/Output
│   ├── __init__.py
│   ├── readers.py       # Data readers
│   └── writers.py       # Data writers
├── visualization/       # Plotting and visualization
│   ├── __init__.py
│   ├── plotly_viz.py   # Plotly visualizations
│   └── matplotlib_viz.py # Matplotlib visualizations
├── mcp/                 # MCP integration
│   ├── __init__.py
│   ├── server.py       # MCP server
│   └── client.py       # MCP client
└── utils/              # Utilities
    ├── __init__.py
    └── helpers.py      # Helper functions
```

### Adding New Modules

1. Create module file in appropriate directory
2. Add `__init__.py` if creating new directory
3. Import in parent `__init__.py`
4. Write tests in `tests/test_<module>.py`
5. Update documentation

## Debugging

### VS Code Configuration

Create `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "justMyCode": true
        },
        {
            "name": "Python: Pytest",
            "type": "python",
            "request": "launch",
            "module": "pytest",
            "args": ["-v"],
            "console": "integratedTerminal",
            "justMyCode": false
        }
    ]
}
```

### Common Issues

#### Import Errors
- Ensure virtual environment is activated
- Check if package is installed in editable mode: `pip install -e .`

#### Test Failures
- Run with verbose output: `pytest -v`
- Use `--pdb` flag to drop into debugger on failure

#### Type Checking Errors
- Run `mypy .` to see all type errors
- Add `# type: ignore` for false positives (document why)

## Performance

### Profiling

```python
import cProfile
import pstats

# Profile function
cProfile.run('my_function()', 'output.prof')

# View results
p = pstats.Stats('output.prof')
p.sort_stats('cumulative').print_stats(20)
```

### Optimization Tips

- Use NumPy vectorized operations
- Avoid Python loops for large arrays
- Cache expensive computations
- Use generators for large datasets

## Documentation

### Building Docs

```bash
# Build HTML documentation
make docs

# Serve locally
make docs-serve
# Visit http://localhost:8000
```

### Writing Documentation

- Update docstrings in code
- Add examples to README
- Create tutorials in `docs/tutorials/`
- Document breaking changes in CHANGELOG

## Release Process

1. **Update version** in `pyproject.toml`
2. **Update CHANGELOG.md** with changes
3. **Run full validation**
   ```bash
   make all
   ```
4. **Create release commit**
   ```bash
   git commit -m "chore: release v1.0.0"
   git tag v1.0.0
   ```
5. **Push with tags**
   ```bash
   git push origin main --tags
   ```
6. **GitHub Actions** will automatically build and deploy

## Getting Help

- Check existing issues on GitHub
- Read the documentation
- Run `make help` for available commands
- Ask in discussions or create an issue
