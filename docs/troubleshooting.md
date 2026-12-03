# Troubleshooting flext-meltano

<!-- TOC START -->

- [🚨 Architecture Compliance Issues](#architecture-compliance-issues)
  - [Direct Import Violations](#direct-import-violations)
- [🔧 Development Issues](#development-issues)
  - [Import Errors](#import-errors)
  - [Type Check Failures](#type-check-failures)
  - [Test Failures](#test-failures)
- [📦 Dependency Issues](#dependency-issues)
  - [Dependency Lock Conflicts](#dependency-lock-conflicts)
  - [Virtual Environment Issues](#virtual-environment-issues)
- [🧪 Testing Issues](#testing-issues)
  - [Coverage Issues](#coverage-issues)
  - [Slow Tests](#slow-tests)
- [🔍 Quality Gate Failures](#quality-gate-failures)
  - [Linting Errors](#linting-errors)
  - [Security Issues](#security-issues)
- [🚫 Common Mistakes](#common-mistakes)
  - [r Pattern Violations](#r-pattern-violations)
  - [Service Pattern Violations](#service-pattern-violations)
- [🆘 Getting Help](#getting-help)
  - [Debug Information](#debug-information)
  - [Support Channels](#support-channels)
- [📋 Debugging Checklist](#debugging-checklist)

<!-- TOC END -->

**Common issues and solutions** for flext-meltano development and usage.

---

## 🚨 Architecture Compliance Issues

### **Direct Import Violations**

**Problem**: Direct `meltano.core.*` imports in source code

```bash
# Check for violations
grep -r "import meltano\|from meltano" src/
```

**Solution**: Use flext-meltano abstractions only

```text
# ❌ Incorrect

# ✅ Correct
```

---

## 🔧 Development Issues

### **Import Errors**

**Problem**: Module import failures

```text
ImportError: cannot import name 'FlextMeltanoService' from 'flext_meltano'
```

**Solution**: Verify installation and environment

```bash
# Check installation
python -c "import flext_meltano; u.Cli.print(flext_meltano.__file__)"

# Reinstall if needed
make setup
```

### **Type Check Failures**

**Problem**: MyPy errors in source code

```bash
# Run type checking
make check
```

**Solution**: Fix type annotations

```text
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

# Ensure proper type hints
# Use concrete union types: t.JsonMapping | None


def process_data(data: dict) -> p.Result[Optional[p.Dict]]:
    # Implementation
    pass
```

### **Test Failures**

**Problem**: Tests failing during development

```bash
# Run the workspace test lifecycle from its root
make tests
```

**Solution**: Common test issues

1. **Missing test data**: Ensure test fixtures are available
1. **Environment setup**: Activate correct virtual environment
1. **Dependencies**: Run `make setup` from the workspace root

---

## 📦 Dependency Issues

### **Dependency Lock Conflicts**

**Problem**: Dependency version conflicts

```bash
# Resolve and publish dependency updates and locks, install them, then converge and validate
make upg
make setup
make check
```

### **Virtual Environment Issues**

**Problem**: Wrong virtual environment or missing dependencies

```bash
# Verify environment
which python
python -m pip list | grep flext

# Use FLEXT workspace environment
cd ../..
source .venv/bin/activate
cd flext-meltano
```

---

## 🧪 Testing Issues

### **Coverage Issues**

**Problem**: Low test coverage or coverage failures

```bash
# Run tests using the configured coverage policy
make tests

# View HTML report
open htmlcov/index.html
```

**Solution**: Focus on critical paths

1. **Core Services**: Ensure service classes have test coverage
1. **Error Handling**: Test r error paths
1. **Integration Points**: Test abstractions with real scenarios

### **Slow Tests**

**Problem**: Test suite running slowly

```bash
# Run the complete suite with the configured test-selection policy
make tests
```

---

## 🔍 Quality Gate Failures

### **Linting Errors**

**Problem**: Ruff linting failures

```bash
# Repair, format and validate (converges in one run)
make check
```

**Common fixes**:

- **Import order**: Use ruff to auto-sort imports
- **Line length**: Break long lines appropriately
- **Unused imports**: Remove unused imports at their source

### **Security Issues**

**Problem**: Bandit security warnings

```bash
# Run the configured quality and security gates
make check
```

**Solution**: Address security concerns

- **Hardcoded passwords**: Use environment variables
- **SQL injection**: Use parameterized queries
- **Path traversal**: Validate file paths

---

## 🚫 Common Mistakes

### **r Pattern Violations**

**Problem**: Not using r for error handling

```text
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)


# ❌ Incorrect
def risky_operation():
    try:
        # operation
        return data
    except Exception:
        return None  # Lost error information


# ✅ Correct
def safe_operation() -> p.Result[p.Dict]:
    try:
        # operation
        return r.ok(data)
    except Exception as e:
        return r.fail(f"Operation failed: {e}")
```

### **Service Pattern Violations**

**Problem**: Not following flext-core service patterns

```text
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)


# ❌ Incorrect
class UtilityClass:
    @staticmethod
    def do_something():
        pass


# ✅ Correct


class FlextMeltanoUtilityService(s):
    def do_something(self) -> p.Result[p.Dict]:
        # Implementation with proper error handling
        pass
```

---

## 🆘 Getting Help

### **Debug Information**

When reporting issues, include:

```bash
# Environment information
python --version

# Package versions
make status

# Error details
make check
```

### **Support Channels**

- **Documentation**: Check the [documentation index](index.md) first
- **Issues**: [GitHub Issues](https://github.com/flext-sh/flext/issues)
- **Architecture**: Review [architecture.md](architecture.md)

---

## 📋 Debugging Checklist

Before reporting issues:

- [ ] Verified correct virtual environment is active
- [ ] Ran `make setup` from the workspace root
- [ ] Checked for direct import violations
- [ ] Ran `make check` to identify issues
- [ ] Reviewed error messages carefully
- [ ] Checked documentation for similar issues

---

**Need more help?** Check the [Development Guide](development.md) for detailed
contributing guidelines.
