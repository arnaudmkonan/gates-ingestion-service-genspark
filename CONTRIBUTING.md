# Contributing to G.A.T.E.S. Ingestion Service

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd gates-ingestion-service-genspark
   ```

2. **Set up environment**
   ```bash
   cp infra/env.example .env
   # Edit .env with your configuration
   ```

3. **Start services**
   ```bash
   docker-compose -f infra/docker-compose.yml up -d
   ```

4. **Run migrations**
   ```bash
   docker-compose -f infra/docker-compose.yml exec db-init python -m scripts.run_migrations
   ```

5. **Run tests**
   ```bash
   docker-compose -f infra/docker-compose.yml exec backend python -m pytest /app/tests/ -v
   ```

## Code Style

- **Python**: Follow PEP 8, use type hints
- **TypeScript/React**: Follow ESLint rules, use TypeScript strict mode
- **Commit messages**: Use conventional commits format

## Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage for new code
- Run tests: `pytest /app/tests/ -v --cov=app`

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Add/update tests
4. Ensure all tests pass
5. Update documentation if needed
6. Submit PR with clear description

## Project Structure

- `backend/` - FastAPI backend application
- `frontend/` - Next.js frontend application
- `cli/` - Command-line interface
- `infra/` - Docker and infrastructure configuration
- `tests/` - Test files

## Questions?

Open an issue or contact the maintainers.
