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

Run the homepage smoke test and save a JUnit report:

```bash
python -m pytest tests/e2e -q --junitxml=tests/.artifacts/junit.xml
```

The test starts its own Docker Compose project with a fresh database and a local
port chosen by Docker. It checks for HTTP 200, the homepage heading, and the
teacher and student buttons. pytest removes the test containers, network, and
database volume when the run ends. The JUnit report is saved in
`tests/.artifacts/`, which Git ignores.
