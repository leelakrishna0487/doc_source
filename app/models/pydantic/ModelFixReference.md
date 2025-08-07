# Model Fix Reference Guide

This guide provides a step-by-step reference for tracking, fixing, and validating model dependencies and import issues across the backend codebase, especially when deprecating or replacing Pydantic models and fields.

---

## 1. **Identify the Model or Field to Remove or Refactor**
- Example: Removing `PatternType` from all models and code.

## 2. **Locate All Definitions and Usages**
- Search for the model/field definition in `crawl_models.py`, `job_models.py`, or other relevant files.
- Use global search for all references (import, usage, docstring, comments):
  - Example: `PatternType`

## 3. **Remove from Model Definitions**
- Remove the enum/class/field from the model file(s).
- Adjust Pydantic schemas and related type hints.

## 4. **Remove from __all__ and Export Lists**
- Update the `__all__` lists in relevant files (e.g., `crawl_models.py`, `job_models.py`, `__init__.py`).
- Remove the string entry (e.g., `"PatternType",`).

## 5. **Remove from Import Statements**
- Remove from all import lists in:
  - `app/config/__init__.py`
  - `app/config/defaults.py`
  - Any other file importing the model/field

## 6. **Check for Indirect Imports**
- Some files import from other modules that re-export the model/field (e.g., `from .crawl_models import ...`).
- Remove from these lists as well.

## 7. **Update Any Downstream Usage**
- Remove or refactor any code that references the removed model/field:
  - Validation schemas
  - API endpoints
  - Business logic
  - Tests

## 8. **Frontend Alignment**
- If the model/field is exposed via API, update frontend types and forms accordingly.
- Remove any usage in TypeScript types, form validation, and UI components.

## 9. **Validate and Test**
- Restart backend (FastAPI/Uvicorn) and check for ImportErrors.
- Run frontend build and check for type or runtime errors.
- Run automated tests if available.

## 10. **Document the Change**
- Update or create a record in `PydanticModelDetail.md` or `ModelFixReference.md` for future reference.
- Note any non-obvious dependency chains or tricky imports.

---

### **Quick Checklist**
- [ ] Removed from model definition
- [ ] Removed from __all__ lists
- [ ] Removed from all import statements
- [ ] Removed from downstream code usage
- [ ] Updated frontend types/UI if needed
- [ ] Backend starts without ImportError
- [ ] Frontend builds without errors
- [ ] Change documented

---

**Tip:** If you see an ImportError for a removed model/field, always check for lingering imports in `config/`, `models/pydantic/`, and test files. Use a global search for the model/field name to catch all references.
