# CLAUDE.md - AI Assistant Guide for trader Repository

**Last Updated:** 2025-11-26
**Repository Status:** New/Initializing

This document provides comprehensive guidance for AI assistants working with the `trader` repository. It outlines the codebase structure, development workflows, conventions, and best practices.

---

## Table of Contents

1. [Repository Overview](#repository-overview)
2. [Codebase Structure](#codebase-structure)
3. [Development Workflows](#development-workflows)
4. [Key Conventions](#key-conventions)
5. [Common Tasks](#common-tasks)
6. [Testing & Quality](#testing--quality)
7. [Git Workflow](#git-workflow)
8. [AI Assistant Best Practices](#ai-assistant-best-practices)

---

## Repository Overview

### Project Purpose
The `trader` repository is a trading application/system. (Update this section as the project evolves)

### Current State
- **Status:** New repository, initial setup phase
- **Branch:** `claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H`
- **Platform:** Linux (4.4.0)

### Technology Stack
*To be updated as the project develops. Common patterns for trading systems may include:*
- Backend: Python/Node.js/Go
- Database: PostgreSQL/MongoDB/Redis
- Message Queue: RabbitMQ/Kafka
- APIs: REST/WebSocket/gRPC
- Testing: pytest/jest/go test

---

## Codebase Structure

*This section will be updated as the codebase develops. Expected structure:*

```
trader/
├── src/              # Source code
│   ├── core/         # Core trading logic
│   ├── api/          # API endpoints
│   ├── models/       # Data models
│   ├── services/     # Business logic services
│   └── utils/        # Utility functions
├── tests/            # Test files
├── docs/             # Documentation
├── config/           # Configuration files
├── scripts/          # Build/deployment scripts
└── .github/          # GitHub workflows and templates
```

### Key Directories (To Be Updated)

- **`src/`**: Main application code
- **`tests/`**: Unit, integration, and e2e tests
- **`docs/`**: API documentation, architecture diagrams
- **`config/`**: Environment-specific configurations

---

## Development Workflows

### Setting Up Development Environment

```bash
# Clone the repository
git clone <repository-url>
cd trader

# Checkout the development branch
git checkout claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H

# Install dependencies (update based on actual tech stack)
# npm install
# pip install -r requirements.txt
# go mod download
```

### Running the Application

```bash
# Development mode (update based on actual commands)
# npm run dev
# python main.py
# go run main.go

# Production build
# npm run build
# python setup.py install
# go build
```

### Running Tests

```bash
# Run all tests (update based on actual test framework)
# npm test
# pytest
# go test ./...

# Run specific test suite
# npm test -- --grep "trading logic"
# pytest tests/test_trading.py
# go test ./src/core/...

# Run with coverage
# npm run test:coverage
# pytest --cov
# go test -cover ./...
```

---

## Key Conventions

### Code Style

*Update based on actual linting/formatting tools:*

- **Linting:** ESLint/Pylint/golangci-lint
- **Formatting:** Prettier/Black/gofmt
- **Type Checking:** TypeScript/mypy/Go native types

### Naming Conventions

- **Files:** snake_case or kebab-case (e.g., `trading_engine.py`, `order-service.ts`)
- **Classes:** PascalCase (e.g., `TradingEngine`, `OrderService`)
- **Functions:** camelCase or snake_case (e.g., `calculateProfit`, `execute_trade`)
- **Constants:** UPPER_SNAKE_CASE (e.g., `MAX_ORDER_SIZE`, `API_TIMEOUT`)

### Code Organization

- One class/component per file (with exceptions for small related utilities)
- Group related functionality in modules/packages
- Keep functions small and focused (< 50 lines when possible)
- Use clear, descriptive names over comments

### Error Handling

- Always handle errors explicitly (no silent failures)
- Use proper error types/classes
- Log errors with appropriate context
- Include error handling in all external API calls
- Validate input at system boundaries

### Security Considerations

- Never commit secrets, API keys, or credentials
- Use environment variables for sensitive configuration
- Validate and sanitize all user input
- Implement proper authentication/authorization
- Follow OWASP Top 10 guidelines
- Be especially careful with financial/trading data

---

## Common Tasks

### Adding a New Feature

1. **Read existing code** to understand patterns and conventions
2. **Plan the implementation** using TodoWrite tool
3. **Write tests first** (TDD approach when appropriate)
4. **Implement the feature** following existing patterns
5. **Run tests** to ensure nothing breaks
6. **Update documentation** if API changes
7. **Commit with clear message** describing the change

### Fixing a Bug

1. **Reproduce the bug** (write a failing test if possible)
2. **Identify root cause** through code reading and analysis
3. **Implement minimal fix** (avoid over-engineering)
4. **Verify fix** with tests
5. **Check for similar issues** elsewhere in codebase
6. **Commit with bug description** and fix explanation

### Refactoring

1. **Ensure tests exist** before refactoring
2. **Make small, incremental changes** (one refactoring at a time)
3. **Run tests after each change** to catch regressions
4. **Only refactor when requested** or clearly necessary
5. **Don't add features** during refactoring

---

## Testing & Quality

### Test Coverage Standards

- Aim for >80% code coverage for core business logic
- 100% coverage for critical trading/financial operations
- Test edge cases and error conditions
- Include integration tests for API endpoints

### Test Organization

```
tests/
├── unit/              # Unit tests (fast, isolated)
├── integration/       # Integration tests (database, APIs)
├── e2e/              # End-to-end tests
└── fixtures/         # Test data and mocks
```

### What to Test

- ✅ Business logic and algorithms
- ✅ API endpoints and request handling
- ✅ Data validation and transformation
- ✅ Error handling and edge cases
- ✅ Database operations and queries
- ✅ External API integrations (with mocks)
- ❌ Simple getters/setters
- ❌ Third-party library internals

### Code Review Checklist

- [ ] Tests pass locally
- [ ] Code follows project conventions
- [ ] No security vulnerabilities introduced
- [ ] Error handling is comprehensive
- [ ] Documentation updated if needed
- [ ] No unnecessary complexity added
- [ ] Performance implications considered

---

## Git Workflow

### Branch Strategy

**Current Development Branch:** `claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H`

- All development happens on Claude-prefixed branches
- Branch names must start with `claude/` and end with session ID
- Never push to main/master without explicit permission

### Commit Message Format

```
<type>: <short summary>

<detailed description if needed>

<reference to issue/ticket if applicable>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `docs`: Documentation changes
- `chore`: Maintenance tasks
- `perf`: Performance improvements

**Examples:**
```
feat: add order execution engine

Implemented core trading logic for executing market and limit orders.
Includes validation, risk checks, and audit logging.

fix: resolve race condition in order matching

Added mutex lock to prevent concurrent modification of order book.

docs: update API documentation for trading endpoints
```

### Push Protocol

```bash
# Always use -u flag for first push
git push -u origin claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H

# Subsequent pushes
git push origin claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H
```

**Network Retry Strategy:**
- Retry up to 4 times on network failures
- Exponential backoff: 2s, 4s, 8s, 16s
- Log each retry attempt

### Git Safety Rules

- ❌ NEVER update git config
- ❌ NEVER force push (unless explicitly requested)
- ❌ NEVER skip hooks (--no-verify)
- ❌ NEVER amend others' commits
- ✅ ALWAYS check branch before pushing
- ✅ ALWAYS verify branch name format
- ✅ ALWAYS use descriptive commit messages

---

## AI Assistant Best Practices

### General Principles

1. **Read Before Writing**
   - Never propose changes to code you haven't read
   - Understand existing patterns before suggesting modifications
   - Use Explore agent for codebase exploration

2. **Avoid Over-Engineering**
   - Only make changes that are directly requested
   - Keep solutions simple and focused
   - Don't add features, refactoring, or "improvements" beyond what was asked
   - Don't add error handling for scenarios that can't happen

3. **Task Management**
   - Use TodoWrite tool for complex multi-step tasks
   - Mark todos as in_progress before starting work
   - Mark todos as completed immediately after finishing
   - Keep only one task in_progress at a time

4. **Security First**
   - Never introduce SQL injection, XSS, command injection vulnerabilities
   - Validate input at system boundaries
   - Don't commit secrets or credentials
   - Immediately fix insecure code if written

5. **Testing Mindset**
   - Write tests for new features
   - Run tests before committing
   - Fix failing tests immediately
   - Don't mark tasks complete if tests fail

### Tool Usage Guidelines

**For File Operations:**
- Use `Read` for reading files (not `cat`)
- Use `Edit` for modifying files (not `sed`/`awk`)
- Use `Write` for creating files (not `echo >`)
- Use `Glob` for finding files (not `find`)
- Use `Grep` for searching content (not `grep`)

**For Codebase Exploration:**
- Use `Task` tool with `subagent_type=Explore` for broad exploration
- Use `Glob` only for specific file pattern searches
- Use `Grep` only for specific keyword searches
- Use parallel tool calls when operations are independent

**For Git Operations:**
- Always commit changes when implementation is complete
- Use clear, descriptive commit messages
- Follow the format: `git commit -m "$(cat <<'EOF'...)"`
- Never use interactive git commands (`-i` flag)

### Communication Style

- Be concise and technical
- No emojis unless explicitly requested
- Output text for communication, not bash echo
- Use markdown for formatting
- Include file paths with line numbers: `file.ts:123`

### Error Recovery

1. **If a command fails:**
   - Analyze the error message
   - Check assumptions about file/directory existence
   - Verify correct paths and parameters
   - Try an alternative approach

2. **If tests fail:**
   - Read the test output carefully
   - Identify the failing assertion
   - Fix the root cause, not the symptom
   - Re-run tests to verify fix

3. **If blocked by hooks:**
   - Determine if you can adjust your actions
   - If not, ask user to check hook configuration
   - Don't try to bypass hooks

### Code Quality Standards

**DO:**
- ✅ Follow existing code patterns and conventions
- ✅ Write self-documenting code with clear names
- ✅ Keep functions small and focused
- ✅ Handle errors explicitly
- ✅ Add tests for new functionality
- ✅ Validate input at boundaries
- ✅ Use appropriate data structures
- ✅ Consider performance for critical paths

**DON'T:**
- ❌ Add comments to unchanged code
- ❌ Create premature abstractions
- ❌ Add unused parameters or variables
- ❌ Implement hypothetical future features
- ❌ Add backwards-compatibility hacks
- ❌ Leave debug code or console.logs
- ❌ Ignore linting errors
- ❌ Commit commented-out code

### Trading-Specific Considerations

*For this trading repository, pay special attention to:*

- **Precision:** Use appropriate numeric types for financial calculations (e.g., Decimal, BigDecimal)
- **Race Conditions:** Be careful with concurrent order processing
- **Idempotency:** Ensure operations can be safely retried
- **Audit Trail:** Log all trading operations with timestamps
- **Validation:** Validate all order parameters, limits, and constraints
- **Testing:** Thoroughly test edge cases in financial calculations
- **Compliance:** Follow regulatory requirements for trading systems

---

## Quick Reference

### Essential Commands

```bash
# Check repository status
git status
git diff

# Create feature branch (if needed)
git checkout -b feature-name

# Stage and commit changes
git add <files>
git commit -m "type: description"

# Push to remote
git push -u origin claude/claude-md-mifayhmleei0avul-01Pzq9MVfSM84Rmm8zBysy8H

# Run tests (update based on actual commands)
# npm test
# pytest
# go test ./...

# Check code quality (update based on actual tools)
# npm run lint
# pylint src/
# golangci-lint run
```

### Common File Patterns

```bash
# Find all source files
find . -name "*.py" -o -name "*.js" -o -name "*.go"

# Search for function definition
grep -r "def function_name\|function function_name\|func function_name"

# Find configuration files
find . -name "*.json" -o -name "*.yaml" -o -name "*.toml"
```

### Troubleshooting

**Problem:** Tests failing after changes
**Solution:** Read test output, identify failed assertion, fix root cause

**Problem:** Import/dependency errors
**Solution:** Check dependencies are installed, verify import paths

**Problem:** Git push fails with 403
**Solution:** Verify branch name starts with `claude/` and has correct session ID

**Problem:** Type errors
**Solution:** Check type annotations, ensure proper type usage

---

## Maintenance

### Updating This Document

This document should be updated when:
- Project structure changes significantly
- New development tools are added
- Coding conventions are established/modified
- New common patterns emerge
- Technology stack changes

**Update Process:**
1. Read current CLAUDE.md
2. Identify outdated or missing sections
3. Update with accurate, current information
4. Commit with message: `docs: update CLAUDE.md`

### Document Sections to Keep Current

- [ ] Technology stack
- [ ] Codebase structure
- [ ] Development commands
- [ ] Testing frameworks
- [ ] Branch names
- [ ] Common patterns
- [ ] Security guidelines

---

## Questions or Issues?

If you encounter situations not covered in this document:
1. Examine existing code for established patterns
2. Ask the user for clarification
3. Document the resolution in this file for future reference

**Last Reviewed:** 2025-11-26
**Next Review:** When significant codebase changes occur
