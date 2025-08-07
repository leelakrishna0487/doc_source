# APIResponse Standardization – Future Task

**Objective:**
Standardize all API endpoints in the backend to use the `APIResponse` model for consistent response wrapping (`success`, `data`, `error`, `metadata`, `timestamp`).

## Why?
- Ensures frontend and client code can uniformly handle all responses and errors
- Matches React Query/handleApiResponse expectations
- Improves maintainability, documentation, and developer experience

## Scope
- Refactor all endpoints (list, detail, create, update, delete, batch, etc.) to return data wrapped in `APIResponse`.
- Update FastAPI `response_model` to `APIResponse` where appropriate
- Remove legacy manual dict wrappers in favor of the model
- Test frontend integration and OpenAPI schema for consistency

## Steps
1. **Audit** all API endpoints for current response format
2. **Update** endpoints to return `APIResponse` with correct fields
3. **Update** `response_model` in FastAPI decorators
4. **Test** each endpoint for correct structure and error handling
5. **Document** migration and update frontend API service if needed

## Notes
- Use generic typing for paginated and nested data where possible: `APIResponse[PaginatedResponse[Job]]`, etc.
- Maintain backward compatibility where required (if any clients depend on legacy format)

---

## Future Task: Remove Direct MongoDBClient Usage
- **Objective:** Remove all direct usage of `app/db/mongodb.py` (`MongoDBClient` and `get_database`) from the codebase.
- **Action:** Refactor all files to use `DatabaseService` from `app/services/database.py` exclusively for MongoDB operations.
- **Why:** Ensures a single, consistent abstraction for database access, simplifies maintenance, and eliminates confusion between multiple database layers.
- **Steps:**
    1. Audit all imports and usage of `MongoDBClient` and `get_database` from `app/db/mongodb.py`.
    2. Refactor code to use `DatabaseService` methods instead.
    3. Remove the legacy `mongodb.py` module after migration is complete.
    4. Test all affected endpoints and services for correct database behavior.
- **Note:** Coordinate with APIResponse standardization to ensure all refactored endpoints return standardized responses.

---
*Created: 2025-08-04*
*Author: Cascade AI (pairing with USER)*
