# /sync-api-docs

Synchronize API documentation with the FastAPI OpenAPI schema.

## Steps

1. Fetch OpenAPI schema from:

http://localhost:8000/openapi.json

2. Extract API routes including:
- path
- method
- description
- request body
- response model

3. Compare with documentation file:

docs/API.md

4. Detect differences:
- new routes
- removed routes
- modified routes

5. Update docs/API.md accordingly.

## Output

Provide a report:

API Changes Detected:
- Added routes
- Removed routes
- Updated routes

Documentation Status:
- Updated successfully
- Manual review required
