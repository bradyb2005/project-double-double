# AI Provenance - Project Double Double

> *(Note: Provenance Entries are not required for Milestone 0 - Foundational Gate)*

#### AI Label Glossary:

| Situation                                                                       | Label            |
| :------------------------------------------------------------------------------ | :--------------- |
| You ask AI to write a function and then modify the generated code.              | `AI-GENERATED` |
| You ask AI for implementation suggestions and then write the function yourself. | `AI-ASSISTED`  |
| You write a function and later ask AI to refactor it.                           | `AI-REVISED`   |
| You write the function without using generative AI.                             | `NO-AI`        |

---

## Milestone 0 - Foundation

### Template: Entry 0

- **Date:** Thursday, September 24
- **Student(s):** @bradyb2005
- **Artifact:** `docs/PROVENANCE.md`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [X] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Verify the template for future Provenance entries.
- **Influence:** Used Gemini to verify the formatting, semantics, and spelling were correct.
- **Validation:** Manually previewed rendered Markdown in GitHub to confirm suggestions formatted properly.
- **PR:** 71

### Entry: GitHub Actions PR label modification
- **Date:** Thursday, September 24
- **Student(s):** @bradyb2005
- **Artifact:** `.github/workflows/auto-label-pr.yml`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** I don't know YML so I had Gemini refactor the existing GitHub automation to auto assign a PR's author to assignee and the remaining 3 group members as reviewers.
- **Influence:** AI fully generated the revised YML code.
- **Validation:** Unable to validate until PR is merged.
- **PR:** #28

---

## Milestone 1 - First Vertical Slice

### Entry: Restaurant route testing

- **Date:** Wednesday, September 30th
- **Student(s):** @bradyb2005
- **Artifact:** `tests/services/test_restaurant_service.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Help prevent testing from creating new restaurants to `restaurants.json`.
- **Influence:** Used Gemini to ask how to prevent that, and it generated a bypass using the `unittest.mock patch` function.
- **Validation:** Ran `python -m pytest`, and verified that testing does not create a restaurant.
- **PR:** #27

### Entry: Restaurant service validation

- **Date:** Wednesday, September 30th
- **Student(s):** @bradyb2005
- **Artifact:** `/.gitignore`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Prevent GitHub from staging `pycache` files from testing.
- **Influence:** Used Gemini to ask how to do that, and figured out to add the lines below:
```bash
.pytest_cache/
*/.pytest_cache/
```
- **Validation:** Ran `python -m pytest`, and verified that new pycache files/folders won't appear in VS Code's source control panel.
- **PR:** #27

### Entry: Pycache .gitignore

- **Date:** Wednesday, September 30th
- **Student(s):** @bradyb2005
- **Artifact:** `app/services/restaurant_service.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Figure out how to type check for phones and postal codes using regex.
- **Influence:** Used Gemini to find the correct regex pattern when original attempts came up null.
- **Validation:** Ran tests in `test_restaurant_service.py` to validate the generated regex's correctness.
- **PR:** #27

### Entry: Restaurant route testing
- **Date:** Tuesday, October 6th
- **Student(s):** @Lxamwastaken
- **Artifact:** `tests/conftest.py` `tests/services/test_menu_item_service.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:**
  - Assisted with understanding pytest fixtures and creating service-layer tests for the menu item feature.
  - Helped identify missing test fixture data (`"menu": []`) required by the new menu functionality.
- **Influence:**
  - Helped diagnose and resolve test failures caused by missing menu data in test fixtures.
- **Validation:**
  - Ran `python -m pytest`, and verified that testing passes 13/13
- **PR:** #31

### Entry: Dummy data for menu items
- **Date:** Saturday, October 10
- **Student(s):** @advvaith~
- **Artifact:** `data/menus.json`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** dummy data for the view menu endpoint
- **Influence:** got dummy data to proceed
- **Validation:** read the output to see if it checks out
- **PR:** #25

### Entry: GitHub Actions PR label modification
- **Date:** Saturday, October 10
- **Student(s):** @mooz-55
- **Artifact:** `tests/rservices/test_restaurant_service`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️

### Entry: Search/Filter tests creation
- **Date:** Thursday, Oct 15th
- **Student(s):** @bradyb2005
- **Artifact:** `tests/conftest.py`, `tests/services/test_restaurant_service.py`, `tests/api/routes/test_restaurant_routes.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Neeeded some help formatting and organizing the tests. I had the base and conditions needed to be tested, but was not completely fammiliar with the python formatting so I wrote my own and used Gemini to review. I then took the format and wrote my own tests under for the otheer conditions.
- **Influence:** AI checked over my test code and fixed formatting and syntax errors
- **Validation:** Unable to validate until PR is merged.
- **PR:** #33

**Date:** Friday, October 16th
- **Purpose:** 
  - Provide automated unit and integration test coverage for the search and filter restaurant feature
- **Influence:**
  - Generated tests across the service and routing layer.
- **Validation:** 
  - Manually approved these tests and ran them using `python -m pytest`.
- **PR:** #37

### Entry: Menu item update bug fix

- **Date:** Tuesday, October 16th
- **Student(s):** @Lxamwastaken
- **Artifact:** `services/restaurant_service.py` 
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** 
  - Assisted solving bug where errors occured updating a single part of an item
- **Influence:**
  - Helped diagnose and resolve error that arose when manually testing
- **Validation:** 
  - Tested updating only item price of restaurant ID 1 and item ID 1 to $150.00
- **PR:** #36

### Entry: Menu item service tests

- **Date:** Friday, October 16th
- **Student(s):** @Lxamwastaken
- **Artifact:** `tests/services/test_menu_item_service.py` 
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** 
  - Generated test cases to fix known errors
- **Influence:**
  - Helped create test case when manually found error arose
- **PR:** #39

### Entry: Frontend scaffold
- **Date:** Friday, October 16
- **Student(s):** @advvaith~
- **Artifact:** `frontend/`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** React + Vite frontend for browsing restaurants and menus, built on the merged backend endpoints
- **Influence:** generated the whole frontend (pages, API client, Vite proxy to the backend)
- **Validation:** ran it against the backend and checked the pages load restaurant and menu data
- **PR:** #42

### Entry: start.sh setup and launch script
- **Date:** Friday, October 16
- **Student(s):** @advvaith~
- **Artifact:** `start.sh`, `README.md`, `.gitignore`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** one command to install Python, Node and all dependencies, then start the backend and frontend on any OS. Also fixed the README setup steps and added manual steps for every platform
- **Influence:** generated the script and the README changes
- **Validation:** ran `./start.sh` with a fresh venv, checked the backend, frontend and `/api` proxy returned 200 and that Ctrl+C left no processes running. Windows and Linux steps untested
- **PR:** #43

### Entry: GitHub Actions CI workflow
- **Date:** Friday, October 16
- **Student(s):** @advvaith~
- **Artifact:** `.github/workflows/ci.yml`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** M1 requires CI that runs pytest automatically in a clean environment on push and pull request
- **Influence:** generated the workflow (backend pytest job, plus a frontend lint and build job)
- **Validation:** copied the repo into a clean directory, installed the dependencies in a fresh venv and ran the same steps. 56 tests passed and the frontend lint and build succeeded. The workflow has not run on GitHub yet
- **PR:** #44

### Entry: OpenAPI documentation for all endpoints
- **Date:** Friday, October 16
- **Student(s):** @advvaith~
- **Artifact:** `backend/app/api/routes/restaurants.py`, `backend/app/main.py`, `backend/app/schemas/error.py`, `backend/app/schemas/restaurant.py`, `backend/app/schemas/menu_item.py`, `backend/tests/test_openapi_docs.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** M1 requires every endpoint to have a description, a response model and documented status codes and errors
- **Influence:** generated the summaries, descriptions, response models, error response documentation and the tests that check them. No endpoint behaviour was changed
- **Validation:** ran the full test suite (61 passed) and sent the same 17 requests to the old and new code on temporary data. Responses were identical except that create and update now also return `rating: 0.0`
- **PR:** #45

### Entry: README and M1 submission doc update
- **Date:** Friday, October 16
- **Student(s):** @advvaith~
- **Artifact:** `README.md`, `docs/submissions/m1-first-vertical-slice.md`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** M1 requires the README to reflect the implementation, and the submission doc linked to the wrong tag
- **Influence:** generated the endpoint table, architecture, frontend, testing and CI sections and the updated structure tree, and corrected the tag link and commit line in the submission doc
- **Validation:** compared the endpoint table (methods, paths, success and error codes) against the generated OpenAPI schema with a script, all 9 endpoints match. Have not viewed the rendered README on GitHub yet
- **PR:** #43

## Milestone 2 - Integrated System

### Entry: M1 bug checks/fixes for M2
- **Date:** Friday, October 16
- **Student(s):** @Lxamwastaken
- **Artifact:** `backend/tests/services/test_restaurant_service.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** To make sure our existing M1 code is rock-solid
- **Influence:** generated a list of potential tests to add to enforce our code's behaviour.
- **Validation:** Implemented tests and ran them
- **PR:** #65

### Entry: Security setup for password hashing
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/core/security.py`, `backend/app/requirements.txt`
- **Label:**
- [x] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Needed to securely hash and verify user passwords for the JSON data storage using bcrypt.
- **Influence:** Generated the `CryptContext` configuration and the `get_password_hash` and `verify_password` utility functions using the `passlib` library.
- **Validation:** Reviewed the implementation to ensure it matches standard passlib security practices and confirmed `passlib[bcrypt]` was successfully added to `requirements.txt`.
- **PR:** #66

### Entry: Fix role type annotation in UserCreate schema
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/schemas/user.py`
- **Label:**
- [ ] AI-GENERATED 🤖
- [x] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Didn't know how to set a default enum value in the `UserCreate` schema.
- **Influence:** Updated the `role` field in `UserCreate` to use the `UserRole` Enum type, and provided the syntax for setting an Enum default value.
- **Validation:** Verified no errors in implementation.
- **PR:** #66

### Entry: Refactor schemas using Base class inheritance
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/schemas/user.py`
- **Label:**
- [ ] AI-GENERATED 🤖
- [x] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Eliminate code duplication between User and UserCreate schemas.
- **Influence:** Provided the UserBase inheritance pattern to share fields and validators across Pydantic models.
- **Validation:** Ensured compliance with standard FastAPI/Pydantic DRY (Don't Repeat Yourself) architectural patterns.
- **PR:** #66

### Entry: Revision suggestion to add UserUpdate schema
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/schemas/user.py`
- **Label:**
- [ ] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [x] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Align Pydantic models with the M2 T1.1 GitHub issue acceptance criteria.
- **Influence:** Generated a `UserUpdate` schema to support partial profile updates.
- **Validation:** Cross-referenced existing code with the GitHub issue tracker (#51).
- **PR:** #66

### Entry: Add update_user method to JSON repository
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/repositories/user_repository.py`
- **Label:**
- [x] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Implement a method to update an existing user by ID within the JSON-based repository.
- **Influence:** Generated the `update_user` repository method leveraging dictionary in-place modification and automatic `last_modified` timestamping, plus demonstrated integration with Pydantic's `model_dump(exclude_unset=True)`.
- **Validation:** Ensured correct Python dictionary `.update()` behavior.
- **PR:** #66

### Entry: Review and correct UserService imports
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/services/user_service.py`
- **Label:**
- [ ] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [x] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Review `user_service.py` logic and fix a bug with the `timezone` import.
- **Influence:** Identified that `timezone` was incorrectly imported from the `time` module instead of `datetime` and provided the corrected import statement.
- **Validation:** Visual code review of the provided screenshot against standard Python library documentation.
- **PR:** #66

### Entry: Fix logic bugs in deactivate_user method
- **Date:** Thursday, November 5
- **Student(s):** @bradyb2005
- **Artifact:** `backend/app/services/user_service.py`
- **Label:**
- [ ] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [x] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [x] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Resolve a boolean logic inversion and a data-persistence crash in the deactivation flow.
- **Influence:** Corrected the `is_active` check and refactored the method to correctly utilize the repository's `update_user` function without redundantly calling `save_users`.
- **Validation:** Ensured correct Python boolean evaluation and prevented a type-mismatch crash during file I/O operations. No tests have been made yet, that will truly validate this fix.
- **PR:** #66

### Entry: Fix user route test environment compatibility
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/api/routes/test_user_routes.py`, `backend/tests/conftest.py`, `pyproject.toml`, `backend/app/requirements.txt`
- **Label:**
- [ ] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [x] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Fix the user route test failure caused by the test dependency override and incompatible bcrypt version.
- **Influence:** Corrected the test fixture imports and user data field, updated the invalid-input expectation, and constrained bcrypt to a Passlib-compatible version.
- **Validation:** Reinstalled dependencies and ran `pytest`; all 68 tests passed.
- **PR:** #66

### Entry: Add user repository tests
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/repositories/test_user_repository.py`
- **Label:**
- [x] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Add automated coverage for the user repository's file operations, lookups, updates, and error handling.
- **Influence:** Generated tests using the existing `users_json` and `user_repository` fixtures, including persistence checks and invalid input scenarios.
- **Validation:** Ran the focused repository tests and the full test suite; all 77 tests passed.
- **PR:** #66

### Entry: Add user service tests
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/services/test_user_service.py`
- **Label:**
- [x] AI-GENERATED 🤖
- [ ] AI-ASSISTED 🤝
- [ ] AI-REVISED ✍️
- [ ] NO-AI ❌
- **AI Tool Used:**
- [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
- [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
- [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
- [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
- [ ] Other: ____
- **Purpose:** Add service-level coverage for user registration, profile access, updates, deactivation, and validation acceptance criteria.
- **Influence:** Generated tests using the existing user fixtures and schema types to verify customer defaults, restaurant roles, generated fields, partial updates, and error handling.
- **Validation:** Ran the focused user service tests and the full test suite; all 89 tests passed.
- **PR:** #66

### Entry: Add project start date workflow
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `.github/workflows/set-project-start-date.yml`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Automatically set an issue's GitHub Project start date when a branch named with the issue number is created.
- **Influence:** Generated a GitHub Actions workflow that parses the issue number from the branch name, locates the issue in the project, and updates its `Start date` field through the Projects GraphQL API.
- **Validation:** Reviewed the workflow configuration and verified the YAML diff formatting. The workflow requires a `PROJECT_TOKEN` secret and a configured project number before live validation.
- **PR:** #67

### Entry: Add JWT security and automatic local secret setup
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/app/core/security.py`, `backend/app/requirements.txt`, `pyproject.toml`, `start.sh`, `.env` configuration, `.gitignore`, `README.md`, `.vscode/settings.json`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Add JWT-based access-token security for M2 login and make the project downloadable and runnable without committing a secret key.
- **Influence:** Added token creation and validation to `security.py`, added the `PyJWT` dependency, generated a local `.env` secret from `start.sh`, loaded the secret at runtime, ignored `.env`, and documented the setup behavior.
- **Validation:** Ran the full test suite with 102 tests passing, verified JWT creation and tamper rejection, checked `start.sh` syntax, and ran `./start.sh --setup-only` to confirm local secret generation.
- **PR:** 71

### Entry: Add login service tests
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/services/test_login_service.py`, `backend/tests/conftest.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Add service-level coverage for successful login, missing accounts, incorrect passwords, and inactive accounts.
- **Influence:** Assisted with organizing shared login fixtures and identifying the service behaviors that require tests.
- **Validation:** Ran the focused login tests and the full test suite; all 110 tests passed.
- **PR:** 71

### Entry: Add login route tests
- **Date:** Friday, November 6
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/api/routes/test_login_routes.py`, `backend/tests/conftest.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Add route-level coverage for successful login, invalid credentials, authentication headers, and request validation.
- **Influence:** Assisted with configuring the FastAPI dependency override and checking the expected HTTP status codes.
- **Validation:** Ran the focused login and user route tests; all 14 tests passed.
- **PR:** 71

### Entry: Configure CI test secret
- **Date:** Saturday, November 7
- **Student(s):** @bradyb2005
- **Artifact:** `.github/workflows/ci.yml`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Fix CI authentication test failures caused by the missing `SECRET_KEY` environment variable.
- **Influence:** Revised the backend test job to provide a non-production secret key during GitHub Actions runs.
- **Validation:** Ran the backend test suite with the CI secret; all 117 tests passed with no warnings. Also verified the Git diff formatting.
- **PR:** 71

### Entry: Build customer account frontend
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifacts:** `frontend/src/api.js`, `frontend/src/App.jsx`, `frontend/src/components/Layout.jsx`, `frontend/src/pages/Login.jsx`, `frontend/src/pages/Register.jsx`, `frontend/src/pages/customer/Account.jsx`, `frontend/src/roles.js`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Implement the frontend required by issue #56 for customer registration, sign-in, and profile management.
- **Influence:** Generated the React routes, forms, API integration, token storage, authenticated profile loading, profile editing, validation, and account navigation using the existing Rubric design system and backend user endpoints.
- **Validation:** Ran the frontend lint and production build; both completed successfully.
- **PR:** #72

### Entry: Add login test-account shortcuts
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifacts:** `frontend/src/pages/Login.jsx`, `backend/data/users.json`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Add login-screen shortcuts for testing customer, restaurant, and admin authentication flows.
- **Influence:** Generated labeled autofill buttons and seeded non-production accounts using the existing user schema and bcrypt password conventions.
- **Validation:** Ran the frontend lint and production build; both completed successfully.
- **PR:** #72

### Entry: Fix backend startup import paths
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/app/api/routes/login.py`, `backend/app/api/routes/users.py`, `backend/app/core/dependencies.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Make the backend start consistently from the documented `backend/` directory.
- **Influence:** Replaced mixed `backend.app` imports with the local `app` package imports used by `uvicorn app.main:app`.
- **Validation:** Verified `from app.main import app` succeeds from `backend/`.
- **PR:** #72

### Entry: Remove landing role chooser
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifact:** `frontend/src/App.jsx`, `frontend/README.md`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Remove the landing role chooser so the application opens directly to sign-in.
- **Influence:** Changed the root route to render the existing login screen and updated the frontend route description.
- **Validation:** Confirmed the route configuration and documentation diff are formatted correctly.
- **PR:** #72

### Entry: Remove remaining role-selection labels
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifacts:** `frontend/src/components/Layout.jsx`, `frontend/src/pages/Login.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Remove residual role-selection language from the direct sign-in experience.
- **Influence:** Hid switch-role links when no role is active and renamed the login page eyebrow to “Sign in.”
- **Validation:** Ran the frontend lint and production build successfully.
- **PR:** #72

### Entry: Confirm sign-out
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifact:** `frontend/src/components/Layout.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Prevent accidental sign-outs.
- **Influence:** Added a confirmation prompt before clearing the access token from either sign-out control.
- **Validation:** Ran the frontend lint and production build successfully.
- **PR:** #72

### Entry: Prefill checkout from customer profile
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifact:** `frontend/src/pages/customer/Cart.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Populate checkout delivery fields from the authenticated customer's account.
- **Influence:** Loaded the signed-in user profile and used its name, phone, and street address as initial checkout values while preserving manually entered values.
- **Validation:** Ran the frontend lint and production build successfully.
- **PR:** #72

### Entry: Align backend test dependency override
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifact:** `backend/tests/conftest.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Restore route-test dependency overrides after normalizing backend imports.
- **Influence:** Updated the fixture to override the same `app.core.dependencies` object used by the running application.
- **Validation:** Ran the full backend suite; all 117 tests passed.
- **PR:** #72

### Entry: Replace switch-role navigation with sign-out
- **Date:** Wednesday, November 11
- **Student(s):** @bradyb2005
- **Artifact:** `frontend/src/components/Layout.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Remove the obsolete role-switching control and provide a clear sign-out action for signed-in users.
- **Influence:** Replaced switch-role links with a sign-out button that clears the access token and navigates to `/login`.
- **Validation:** Ran the frontend lint and production build successfully.
- **PR:** #72

### Entry: Cart totals tests

- **Date:** Tuesday, November 17
- **Student(s):** @Lxamwastaken
- **Artifacts:** `backend/tests/services/test_cart_service.py`, `backend/tests/routes/test_cart_routes.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** The old tests expected `total` to be the price before tax. Update them for the new totals and add tests for the three charges.
- **Influence:** Worked out the new expected numbers and wrote the new test cases (empty cart, rounding, unknown item, charge breakdown). I edited the old assertions to check `subtotal` and `total`.
- **Validation:** Ran `python -m pytest` and all tests passed.
- **PR:** #75

### Entry: Cart business rules tests

- **Date:** Tuesday, November 17
- **Student(s):** @Lxamwastaken
- **Artifacts:** `backend/tests/services/test_cart_service.py`, `backend/tests/routes/test_cart_routes.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Cover each acceptance criteria in issue #57 with tests: unavailable items, inactive customers, and invalid quantities (0, negative, decimals).
- **Influence:** . The inactive-customer route test first expected a 400 and failed with a 401. I changed it to expect 401 after we found the auth dependency rejects inactive users before the cart service runs. Helped finding necessary tests to modify after tests kept failing.
- **Validation:** Ran `python -m pytest`, and all 187 tests pass and tested the endpoints by hand.
- **PR:** #76

### Entry: Order business rules tests

- **Date:** Tuesday, November 18
- **Student(s):** @mooz-55 (Caden)
- **Artifacts:** `backend/tests/services/test_order_service.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [x] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Review failed tests when issues came from bugs in formatting or syntax. Assisted with making a mock for testing.
- **Influence:** . Used ChatGPT to assist with mock code, as I kept running into syntax errors. Used ChatGPT to review syntax in tests when tests failed due to misformatted tests.
- **Validation:** Ran `python -m pytest`, and all tests in `backend/tests/services/test_order_service.py` ran.
- **PR:** #77

### Entry: Frontend cart, checkout and order confirmation

- **Date:** Thursday, November 19
- **Student(s):** @Lxamwastaken
- **Artifacts:** `frontend/src/api.js`, `frontend/src/cartStore.js`, `frontend/src/pages/customer/Cart.jsx`, `frontend/src/pages/customer/RestaurantDetail.jsx`, `frontend/src/pages/customer/OrderConfirmation.jsx`, `frontend/src/components/Layout.jsx`, `frontend/src/App.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #61 requires a checkout view, a Place Order button wired to the backend, an order confirmation screen and friendly error messages. The frontend cart was a localStorage demo, so it also had to move onto the real cart endpoints.
- **Influence:** Generated the cart and checkout API functions, a backend-backed cart store, the rewritten Cart and RestaurantDetail pages and the new confirmation page. Names and prices come from the menu because the backend cart stores only ids and quantities. Delivery details come from the customer's account because checkout takes no request body. The confirmation page reads the checkout response from sessionStorage until the order retrieval endpoint (#63) exists.
- **Validation:** `npm run lint` and `npm run build` pass. Ran the app against the backend: added an item, viewed the cart, placed the order, checked the confirmation page and the saved order in `orders.json`, and tried the unavailable-item and stopped-backend cases.
- **PR:** #78

### Entry: Frontend order history and order details

- **Date:** Thursday, November 19
- **Student(s):** @advvaith
- **Artifacts:** `frontend/src/api.js`, `frontend/src/pages/customer/Orders.jsx`, `frontend/src/pages/customer/OrderTracker.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #64 requires an order history page listing past orders with date, total and status, a details view with the itemized list and total, and handling for an empty history. The Orders and order pages still read from the localStorage demo store.
- **Influence:** Generated the `getOrders` and `getOrder` API functions, the order status and formatting helpers, and the rewritten Orders and order details pages. Removed the demo Cancel button from the order details page, and the progress list shows only the current status.
- **Validation:** `npm run lint` and `npm run build` pass. Ran the app and checked the order list, the details page, the empty history, another customer's order (Order not found) and the signed-out state, in Chromium and WebKit at phone and desktop widths.
- **PR:** #80

### Entry: Missing cart service tests (RemoveFromCart and ClearCart)

- **Date:** Friday, November 20
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/tests/services/test_cart_service.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** M2 requirements mandate test coverage for all cart service operations. Two test classes were left empty: `TestRemoveFromCart` and `TestClearCart`. Generated comprehensive tests to complete M2 test coverage.
- **Influence:** Generated 12 test cases total (6 per class) following existing test patterns in the codebase. Tests cover: item removal with verification, error handling for invalid items, inactive user restrictions, and data persistence. Clear cart tests cover: clearing operations, empty cart handling, inactive user blocks, and repository persistence verification.
- **Validation:** Ran `python -m pytest backend/tests/services/test_cart_service.py` and all 34 tests pass. Tests follow naming conventions and assertion patterns consistent with existing test suite.
- **PR:** #85

### Entry: Integration test for complete customer workflow

- **Date:** Friday, November 20
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/tests/routes/test_integration_workflow.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** M2 requirements mandate at least 1 integrated test per team member demonstrating the complete workflow: Customer Registration → Browse Restaurants → Add to Cart → Checkout → Order Created. Generated comprehensive integration test class to validate end-to-end system behavior.
- **Influence:** Generated 5 integrated test methods following existing route test patterns. Tests verify: complete workflow from registration to order creation, deactivated customer rejection, unavailable item rejection at checkout, price revalidation during checkout, and single-restaurant constraint enforcement.
- **Validation:** Test file created with 320 lines demonstrating all major business rules and workflow steps. Tests follow naming conventions and assertion patterns consistent with existing test suite.
- **PR:** #85

---

## Milestone 3

### Entry: Order validation and checkout refactor

- **Date:** Monday, November 30, 2026
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/app/schemas/restaurant.py`, `backend/app/services/order_service.py`, `backend/tests/services/test_order_service.py`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Draft issue #88's order validation changes and refactor checkout to separate responsibilities.
- **Influence:** Copilot added restaurant activity and operating-hours fields, customer and restaurant checks, menu item activity validation, and tests. It then separated availability, validation, and pricing into components and refactored checkout to coordinate them. Current menu prices were already recalculated at checkout.
- **Validation:** Ran `cd backend && ../.venv/bin/python -m pytest -q`; 256 tests passed. This verifies the existing tests, not every operating-hours edge case.
- **PR:** Not yet assigned.

### Entry: Fixed UTC restaurant hours

- **Date:** Monday, November 30, 2026
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/app/schemas/restaurant.py`, `backend/app/services/order_service.py`, `backend/tests/routes/test_integration_workflow.py`, `backend/tests/routes/test_restaurant_routes.py`, `backend/tests/services/test_order_service.py`, `README.md`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Store weekly restaurant hours in fixed UTC and validate them at checkout.
- **Influence:** Copilot added UTC schedule validation, overnight handling, documentation, and tests. It also drafted frontend controls and conversion, which were removed to keep issue #88 backend-only. The fixed UTC choice means local times shift when daylight saving changes.
- **Validation:** `cd backend && ../.venv/bin/python -m pytest -q` passed 269 tests.
- **PR:** Not yet assigned.

### Entry: Validate orders before persistence

- **Date:** Monday, November 30, 2026
- **Student(s):** @bradyb2005
- **Artifacts:** `backend/app/schemas/order.py`, `backend/app/services/order_service.py`, `backend/tests/services/test_order_service.py`, `README.md`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [x] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Validate the order structure before saving or clearing the cart.
- **Influence:** Copilot added an `OrderCreate` schema shared with the existing response schema, used it during checkout, and added a test for invalid order data.
- **Validation:** `cd backend && ../.venv/bin/python -m pytest tests/services/test_order_service.py tests/routes/test_order_routes.py tests/routes/test_integration_workflow.py tests/repositories/test_order_repository.py -q` passed 69 tests.
- **PR:** Not yet assigned.

### Entry: Test revisions for order lifecycle

- **Date:** Thursday, Dec 3
- **Student(s):** @mooz-55
- **Artifacts:** `backend\tests\services\test_order_service.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [x] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [x] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [ ] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Revise written tests regarding order lifecycle so that tests correctly cover scenarios.
- **Influence:** Askeed ChatGPT to review the tests I had written and check that they accurately test what I expected and understood them to cover. Modified some of the tests I had written to mach better syntax recieved from ChatGPT and joined several tests together so that they iterated over the whole life cycle instead of testing each combination.
- **Validation:** Manually reviewed and tested each one changed. All tests passed and correctly validated scenarios. 
- **PR:** #99

### Entry: Frontend reporting views

- **Date:** Thursday, December 3
- **Student(s):** @advvaith
- **Artifacts:** `frontend/src/api.js`, `frontend/src/roles.js`, `frontend/src/App.jsx`, `frontend/src/components/Reports.jsx`, `frontend/src/components/RequireRole.jsx`, `frontend/src/pages/owner/OwnerReports.jsx`, `frontend/src/pages/admin/AdminReports.jsx`, `frontend/src/pages/customer/Account.jsx`, `frontend/src/pages/RoleSelect.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #96 requires read-only report views for restaurant and admin accounts: revenue, most-ordered menu items and order counts by status.
- **Influence:** Generated the report API functions, a shared `Reports` component with the three report sections, a `RequireRole` gate that only shows a page to the matching account type, an owner Reports page for the signed-in restaurant, an admin Reports page with an "All restaurants" or single-restaurant picker, an Admin role with its own navigation, and links to the reports from the account page.
- **Validation:** `npm run lint` and `npm run build` pass. Ran the app with sample orders and checked the admin page for all restaurants and for one restaurant, the restaurant account's page, the account page links, and the signed-out, customer and wrong-role states in headless Chrome at desktop width, with no console errors.
- **PR:** #103

### Entry: Driver role, DriverService and delivery endpoints

- **Date:** Thursday, December 3
- **Student(s):** @Lxamwastaken
- **Artifacts:** `backend/app/schemas/user.py`, `backend/app/schemas/order.py`, `backend/app/services/driver_service.py`, `backend/app/routes/deliveries.py`, `backend/app/main.py`, `backend/tests/services/test_driver_service.py`, `backend/tests/routes/test_delivery_routes.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #92 adds a driver role and a service that lets drivers view available deliveries, accept an order and complete their own deliveries. The driver frontend (#93) needs HTTP endpoints for this.
- **Influence:** Assisted the `DRIVER` role, the `driver_id` field on orders, `DriverService` (available deliveries, history, accept, complete), the `DriverDelivery` response schema, the four delivery routes and the service and route tests. A driver only sees delivery-pending orders and their own deliveries, and responses never include customer details, items or prices. 
- **Validation:** Ran `python -m pytest`, and all tests pass.
- **PR:** #109

### Entry: Driver frontend

- **Date:** Thursday, December 3
- **Student(s):** @Lxamwastaken
- **Artifacts:** `frontend/src/pages/driver/Deliveries.jsx`, `frontend/src/api.js`, `frontend/src/roles.js`, `frontend/src/App.jsx`, `frontend/src/components/Layout.jsx`, `frontend/src/pages/Login.jsx`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #93 requires a frontend for the driver role: available deliveries, delivery progress, delivery history and user settings, with no customer details or order contents.
- **Influence:** Generated the driver page and API functions, and showed how to wire the driver role into the existing nav, routes, redirects and login. I applied the code and adapted it to the existing admin and owner role handling in `Layout.jsx` and `Login.jsx`.
- **Validation:** `npm run lint` and `npm run build` pass. Ran the app against the backend: signed in as a driver, accepted and completed a delivery, and checked history and the customer login.
- **PR:** #111

### Entry: Choosing how menu items are removed

- **Date:** Friday, December 4
- **Student(s):** @advvaith
- **Artifacts:** `backend/app/routes/restaurants.py`, `backend/app/services/restaurant_service.py`, `backend/app/services/cart_service.py`
- **Label:**
  - [ ] AI-GENERATED 🤖
  - [x] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #97 requires restaurants to be able to remove items from their menu.  I needed to decide whether a removed item should be erased from the restaurant data file or kept and hidden.
- **Influence:** Asked Claude on what the standard practice for this kind ofs stuff is. New menu items get the highest existing ID plus one, so erasing the newest item would let the next new item reuse its ID. Carts still holding that ID would then check out the wrong item, and the popular-items report would merge the two item sales. I chose to hide removed items with "active": false since checkout already rejects inactive items and the ID is never reused.
- **Validation:** Reviewed both options against the existing code before choosing. Ran pytest, and all tests pass.
- **PR:** #115

### Entry: Frontend Dockerfile and nginx config

- **Date:** Friday, December 4
- **Student(s):** @advvaith
- **Artifacts:** `frontend/Dockerfile`, `frontend/nginx.conf`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** Issue #118 requires the app to run with docker compose up, with the frontend served by nginx and /api requests forwarded to the backend container.
- **Influence:** Generated the frontend Dockerfile and nginx config. The Dockerfile builds the React app with Node, then serves the built files with nginx. The nginx config forwards /api/ requests to the backend service with the /api prefix removed, the same way the Vite dev server does, and serves index.html for app routes so refreshing a page such as /owner/menu works.
- **Validation:** Ran docker compose up --build in a separate copy of the repo. Checked that the home page and /owner/menu load on refresh, API requests go through /api, signing in works, and the owner menu loads in the browser with no console errors.
- **PR:** #119
### Entry: M3 release packaging (release images, docs/milestone3)

- **Date:** Friday, December 4
- **Student(s):** @bradyb2005
- **Artifacts:** `docker-compose.yml`, `backend/Dockerfile`, `backend/.dockerignore`, `frontend/nginx.conf`, `build-release.sh`, `docs/milestone3/`, `README.md`
- **Label:**
  - [x] AI-GENERATED 🤖
  - [ ] AI-ASSISTED 🤝
  - [ ] AI-REVISED ✍️
  - [ ] NO-AI ❌
- **AI Tool Used:**
  - [ ] Gemini <img src="https://shorturl.at/aT3Bx" width="16" align="top 60%"/>
  - [ ] ChatGPT <img src="https://shorturl.at/BmeCK" width="16" align="top 60%"/>
  - [x] Claude <img src="https://shorturl.at/pAFE7" width="16" align="top 60%"/>
  - [ ] Copilot <img src="https://shorturl.at/P9VwD" width="16" align="top 60%"/>
  - [ ] Other: ____
- **Purpose:** The M3 Dockerized release is pass/fail: the Teaching Team runs the submitted image .tar files with our compose file and will not rebuild images, edit configuration or create files. The compose file built from source and needed a hand-made `.env`, and the demo data was not in the backend image.
- **Influence:** Generated the changes. Compose now names the images (`double-double-backend:m3`, `double-double-frontend:m3`) so loaded images are used, pins `linux/amd64`, sets a demo `SECRET_KEY` default instead of requiring `.env`, and keeps data in a named volume seeded from the image. The backend image now includes the demo data. nginx allows request bodies up to 20 MB because logo and menu photo uploads are base64 JSON and went over nginx's 1 MB default. Added `build-release.sh` to build and save `backend-m3.tar` and `frontend-m3.tar`, bundle them with the compose file and a README into `double-double-m3.zip`, and sync `docs/milestone3`, plus deployment, configuration, demo account and demo scenario docs.
- **Validation:** Checked the demo scenarios in the docs against the checkout, order status and menu item code. Built both images for linux/amd64 without attestations, saved `backend-m3.tar` (69 MB) and `frontend-m3.tar` (33 MB), deleted the local images, then loaded the tars and ran `docker compose up --no-build` from a folder holding only the two tars and `docker-compose.yml`, with no `.env`. The frontend loaded, `/api/health` answered through nginx, all four demo accounts signed in, a customer checkout created an order that was still there after restarting the backend, and a 2 MB request was no longer rejected by nginx.
- **PR:** TBD
