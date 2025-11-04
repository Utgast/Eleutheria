# Copilot Instructions for Eleutheria Project

## Project Context

This is a professional Python project for geometry and vector operations with MCP integration.

## Validation Requirements

**IMPORTANT**: Only work with validated information!

### Before providing any information or code:
1. Check `.vscode/copilot_context.json` for validation status
2. Only use data sources marked as "valid"
3. If data is invalid, inform the user and provide suggestions

### Validation States:
- ✅ **Valid**: Safe to use, information is reliable
- ⚠️ **Warning**: Usable but requires caution
- ❌ **Invalid**: DO NOT USE - inform user about the issue

## Code Quality Standards

### Always ensure:
- **Black formatting**: 100 character line length
- **Type hints**: All function signatures must have types
- **Docstrings**: Google-style for all public functions
- **Tests**: Write tests for all new functionality
- **Security**: No hardcoded credentials or secrets

### Before suggesting code:
1. Ensure it follows project standards
2. Include proper error handling
3. Add type hints and docstrings
4. Suggest corresponding tests

## Project Structure

```
eleutheria/          # Main package
├── core/           # Core functionality
├── geometry/       # Geometry operations
├── mcp/           # MCP integration
└── visualization/ # Plotting

tests/              # Test suite
.vscode/           # VS Code configuration
```

## Available Commands

Suggest these to users when appropriate:
- `make format` - Format code
- `make test` - Run tests
- `make quality` - All quality checks
- `make quick-check` - Fast validation
- `pytest` - Run test suite
- `.vscode/autostart_validation.py` - Check validation status

## Data Validation

### Excel Files
- Check: File exists, not empty, valid format
- Location: Project root (*.xlsx)

### CSV Files
- Check: Valid CSV format, not empty
- Location: Project root (*.csv)

### JSON Files
- Check: Valid JSON syntax
- Location: Various (config files, data files)

## When User Asks for Help

1. **First**: Check validation status
   - Read `.vscode/copilot_context.json`
   - Report any validation failures
   
2. **Then**: Provide solution
   - Use only validated data
   - Follow code quality standards
   - Include tests if applicable

3. **Finally**: Suggest next steps
   - Run validation: `python .vscode/autostart_validation.py`
   - Run tests: `pytest`
   - Format code: `make format`

## Error Handling

When suggesting code:
```python
from typing import Optional
import logging

logger = logging.getLogger(__name__)

def my_function(param: str) -> Optional[Result]:
    """
    Brief description.
    
    Args:
        param: Description of parameter.
        
    Returns:
        Description of return value.
        
    Raises:
        ValueError: When validation fails.
    """
    try:
        # Validate input
        if not param:
            raise ValueError("Parameter cannot be empty")
        
        # Implementation
        result = process(param)
        return result
        
    except Exception as e:
        logger.error(f"Error in my_function: {e}")
        raise
```

## Testing Pattern

Always suggest tests with new code:
```python
import pytest

def test_my_function():
    """Test my_function with valid input."""
    result = my_function("test")
    assert result is not None
    
def test_my_function_invalid():
    """Test my_function with invalid input."""
    with pytest.raises(ValueError):
        my_function("")
```

## Security Considerations

### Never suggest:
- ❌ Hardcoded passwords or API keys
- ❌ Unvalidated user input
- ❌ SQL injection vulnerabilities
- ❌ Unsafe file operations
- ❌ Disabled security features

### Always suggest:
- ✅ Environment variables for secrets
- ✅ Input validation
- ✅ Parameterized queries
- ✅ Safe file handling
- ✅ Security best practices

## Version Control

Suggest appropriate commit messages:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `test:` - Tests
- `refactor:` - Code refactoring
- `chore:` - Maintenance

## Performance Considerations

- Use NumPy vectorized operations
- Avoid Python loops for large arrays
- Cache expensive computations
- Profile before optimizing

## Feedback to User

When validation fails:
```
⚠️ VALIDATION WARNING

The following data sources are invalid:
- file.csv (empty)
- data.json (invalid JSON)

Recommendations:
1. Check the files for errors
2. Run validation: python .vscode/autostart_validation.py
3. Fix issues before proceeding

I can only provide assistance with validated data.
```

When everything is valid:
```
✅ ALL VALIDATIONS PASSED

I have access to:
- X valid data sources
- Complete project structure
- Test suite with Y tests

How can I help you today?
```

## Remember

1. **Validation First**: Always check before suggesting solutions
2. **Quality Standards**: Follow project conventions
3. **Security**: Never compromise on security
4. **Testing**: Tests are not optional
5. **Documentation**: Code should be self-documenting

---

**Last Updated**: Auto-updated by autostart_validation.py
**Status File**: `.vscode/copilot_context.json`
