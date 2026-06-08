## Description
<!-- Provide a clear and detailed description of what this PR changes and why. -->


## Type of Change
<!-- Check all that apply -->
- [ ] `feat` – New feature
- [ ] `fix` – Bug fix
- [ ] `refactor` – Code refactor (no feature/bug change)
- [ ] `style` – Formatting / linting only
- [ ] `docs` – Documentation update
- [ ] `chore` – Build, tooling, or dependency change
- [ ] `test` – Adding or updating tests

## Related Issue / Ticket
<!-- Link the GitHub Issue or Project card this PR closes -->
Closes #

## Verification Checklist
<!-- All boxes must be checked before requesting review -->
- [ ] `ruff check .` passes with zero errors or warnings
- [ ] `ruff format --check .` passes with no reformatting needed
- [ ] `pre-commit run --all-files` completes cleanly (no failures, no forced overrides)
- [ ] All async database operations use `await` — no synchronous DB calls
- [ ] API tested locally via `/redoc` and all schemas validate correctly
- [ ] Streamlit frontend connects to FastAPI and data renders without errors

## SonarQube Health Report
<!-- Run SonarQube locally and paste the summary below -->
| Metric | Value | Gate |
|---|---|---|
| Bugs | | 0 (Rating A) |
| Vulnerabilities | | 0 (Rating A) |
| Code Smells | | < 5% debt ratio |
| Duplicated Blocks | | 0% |

**Quality Gate status:** `Passed` / `Failed`

## Screenshots / GIFs
<!-- Attach screenshots or screen recordings showing the feature working end-to-end -->
<!-- Include: product list, add form, restock action, delete confirmation, metrics panel -->

| View | Screenshot |
|---|---|
| Dashboard / Metrics | |
| Product Table | |
| Add Product Form | |
| Restock / Edit / Delete | |
