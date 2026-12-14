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
teacher and student buttons. The Excel test uploads the sample workbook through
Create Meeting and checks for two students and three 20-minute slots in MySQL.
The preference test uses separate browser sessions for TEST1001 and TEST1002.
Both students drag 10:00-10:20 above 10:20-10:40. The test checks the saved
rankings, confirms TEST1001 submitted first, and checks the teacher sees 2/2.

pytest removes the test containers, network, and database volume when the run
ends. Git ignores the JUnit report in `tests/.artifacts/`.
