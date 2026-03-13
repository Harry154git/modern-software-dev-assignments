# /test-backend

Run the backend test workflow and summarize the results.

## Steps

1. Run backend tests:
   pytest -q backend/tests

2. If tests fail:
   - Summarize which tests failed
   - Show the error trace
   - Suggest possible fixes

3. If tests pass:
   - Run formatting checks
   - Run lint checks

Commands:

make format
make lint

4. Provide a summary report.

Output format:

Test Status:
- Passed tests
- Failed tests

Code Quality:
- Formatting status
- Linting status

Next Steps:
- Suggested improvements.
