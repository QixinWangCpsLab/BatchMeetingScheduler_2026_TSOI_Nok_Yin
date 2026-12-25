# Playwright tests

Run these commands from the repository root on the same machine as Docker. If
you use VS Code Remote SSH, use its remote terminal. You need Python 3.10 or
newer with `venv` and pip, and access to Docker Engine with Docker Compose.

```bash
python3 -m venv /tmp/capstone-playwright
source /tmp/capstone-playwright/bin/activate
python -m pip install -r tests/e2e/requirements.txt
python -m playwright install chromium
```

Run the browser tests and save a JUnit report:

```bash
python -m pytest tests/e2e -q --junitxml=tests/.artifacts/junit.xml
```

The test run starts its own Docker Compose project with a fresh database and a
local port chosen by Docker. The homepage test checks for HTTP 200 and the
teacher and student buttons. The import test uploads each sample file (.xlsx, .xls and .csv) through
Create Meeting and checks for two students and three 20-minute slots in MySQL.
The preference test uses separate browser sessions for TEST1001 and TEST1002.
Both students drag 10:00-10:20 above 10:20-10:40. The test checks the saved
rankings, confirms TEST1001 submitted first, and checks the teacher sees 2/2.

pytest removes the test containers, network, and database volume when the run
ends. Git ignores the JUnit report in `tests/.artifacts/`.

## Deadline, allocation and Excel tests

- Deadline tests move one test meeting's deadline into the past. They check
  both a late login and a form opened before the deadline but submitted late.
  Neither should save preferences. The teacher should still see 0/2.
- The allocation test opens the teacher results after the deadline. It expects
  TEST1001 to get 10:00-10:20 and TEST1002 to get 10:20-10:40. It checks
  the teacher's table and each student's own result.
- The Excel tests expect an extra name column to be ignored. They assume
  duplicate IDs, blank IDs and a missing header should cause the entire
  import to be rejected without leaving student records behind.
