# Migration Plan: Modularizing Pydantic Models

## Objective
Refactor large, monolithic model files (e.g., `crawl_models.py`, `job_models.py`, `config_models.py`) into smaller, logically organized modules for maintainability, clarity, and scalability.

---

## Step-by-Step Migration Plan

### 1. **Analyze and Group Models**
- Review each large model file.
- Identify logical groupings: enums, core configs, filters, jobs, notifications, validators, etc.

### 2. **Design New Structure**
- For each model file, design a new folder structure. Example for `crawl_models.py`:

```
app/models/pydantic/crawl_models/
├── __init__.py
├── enums.py
├── base_config.py
├── filters.py
├── job.py
├── validators.py
```
- Repeat for `job_models.py`, `config_models.py`, etc.

### 3. **Move Code**
- Move classes, enums, and validators into their new files based on grouping.
- Extract any duplicated or reusable validators into `validators.py`.

### 4. **Set Up `__init__.py`**
- In each new model folder, re-export all public classes, enums, and functions in `__init__.py` for backward compatibility.
- Example:
  ```python
  from .enums import *
  from .base_config import *
  from .filters import *
  from .job import *
  from .validators import *
  ```

### 5. **Update Imports in Codebase**
- Update all backend code (APIs, services, scripts, tests) to use the new import paths **if not using re-exports**.
- If using re-exports, most old imports will continue to work, but new code should use the new structure.

### 6. **Test Thoroughly**
- Run all backend tests and start the FastAPI server to ensure no ImportErrors or runtime issues.
- Check OpenAPI docs for correct schema exposure.

### 7. **Regenerate Frontend Types (If Needed)**
- If you use OpenAPI or datamodel-codegen to generate TypeScript types, regenerate after the refactor.

### 8. **Document the Structure**
- Add or update a `README.md` in each model folder explaining the structure and import strategy.
- Document any shared validators/utilities.

### 9. **Communicate With Team**
- Announce the new structure and migration plan to all contributors.
- Encourage use of the new structure for all new models and validators.

---

## Notes
- Refactor one model file at a time to reduce risk.
- Use re-exports in `__init__.py` to minimize disruption.
- Keep PRs focused and well-documented.
- Update documentation and onboarding guides as needed.

---

**This plan can be adapted for any large Pydantic model file in the codebase.**
