# Repository Guidance for Claude Code

This repository contains assignments for CS146S: The Modern Software Developer.

## Project Overview

The Week4 starter application is a developer command center built with:

- FastAPI backend
- SQLite database
- Static frontend

## Directory Structure

backend/
    FastAPI application code
    main entry: backend/app/main.py

frontend/
    Static frontend served by FastAPI

data/
    SQLite database and seed scripts

docs/
    Documentation and developer tasks

## Running the Application

Activate environment:

conda activate cs146s

Run server:

make run

Application will start at:

http://localhost:8000

API documentation:

http://localhost:8000/docs

## Testing

Run backend tests:

make test

Tests are located in:

backend/tests

## Code Quality

Formatting:

make format

Linting:

make lint

Tools used:

- black
- ruff
- pytest

## Development Workflow

When adding a feature:

1. Write or update tests
2. Implement code changes
3. Run /test-backend automation
4. Verify formatting and linting
