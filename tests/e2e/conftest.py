import os
import secrets
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import parse_qs, urlsplit
from uuid import UUID
from zoneinfo import ZoneInfo

import pytest
from playwright.sync_api import Page, expect


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def test_compose():
    """Run commands against the temporary Compose project."""
    project_name = f"capstone-e2e-{secrets.token_hex(6)}"
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("COMPOSE_")
        and key not in {"WEB_PORT", "DB_PASSWORD", "MYSQL_ROOT_PASSWORD"}
    }

    with TemporaryDirectory(prefix="capstone-e2e-") as directory:
        env_file = Path(directory) / "test.env"
        env_file.write_text(
            "WEB_PORT=0\n"
            f"DB_PASSWORD={secrets.token_hex(24)}\n"
            f"MYSQL_ROOT_PASSWORD={secrets.token_hex(24)}\n",
            encoding="utf-8",
        )
        compose = [
            "docker", "compose", "--ansi", "never",
            "--file", str(PROJECT_ROOT / "compose.yaml"),
            "--env-file", str(env_file),
            "--project-name", project_name,
        ]

        def run_compose(*args, capture_output=False, timeout=120):
            return subprocess.run(
                [*compose, *args],
                cwd=PROJECT_ROOT,
                env=environment,
                text=True,
                capture_output=capture_output,
                check=True,
                timeout=timeout,
            )

        try:
            run_compose("up", "--build", "--wait", "--wait-timeout", "120", timeout=600)
            yield run_compose
        finally:
            run_compose("down", "--volumes", "--rmi", "local")


@pytest.fixture(scope="session")
def base_url(test_compose):
    """Give Playwright the temporary site's URL."""
    address = test_compose("port", "web", "80", capture_output=True).stdout.strip()
    host, _, port = address.rpartition(":")
    if host != "127.0.0.1" or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise RuntimeError(f"Expected a local test port, got {address!r}")
    return f"http://{address}/testwsqlnew/"


@pytest.fixture(scope="session")
def select_rows(test_compose):
    """Read rows from the test database without changing its data."""
    def select(statement: str) -> list[str]:
        result = test_compose(
            "exec", "-T", "db", "sh", "-ec",
            'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql --protocol=TCP --host=127.0.0.1 '
            '--batch --skip-column-names --user="$MYSQL_USER" "$MYSQL_DATABASE" --execute="$1"',
            "mysql", f"START TRANSACTION READ ONLY;\n{statement};\nROLLBACK;",
            capture_output=True,
        )
        return result.stdout.splitlines()

    return select


FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


@pytest.fixture
def upload_workbook(page):
    def upload(filename):
        today = datetime.now(ZoneInfo("Asia/Hong_Kong")).date()
        deadline = today + timedelta(days=7)
        meeting_date = today + timedelta(days=14)

        page.goto("createmeeting.html")
        page.get_by_label("Meeting title").fill("Excel Import Test")
        page.get_by_label("Subject title").fill("Capstone Test")
        page.get_by_label("Teacher name").fill("Test Teacher")
        page.get_by_label("Duration of each meeting (minutes)").fill("20")
        page.get_by_label("How many preferred days should a student choose?").fill("1")
        page.get_by_label("For each preferred day, how many preferred time-slots should a student choose?").fill("2")
        page.get_by_label("Deadline for Input").fill(f"{deadline}T17:00")
        page.get_by_label("Date :").fill(str(meeting_date))
        page.locator('[name="day1startime[]"]').fill("10:00")
        page.locator('[name="day1endtime[]"]').fill("11:00")
        page.locator('input[name="importfile"]').set_input_files(FIXTURES / filename)
        page.get_by_role("button", name="Submit").click()

        return meeting_date

    return upload


@pytest.fixture
def imported_meeting(page, upload_workbook, request):
    meeting_date = upload_workbook(getattr(request, "param", "student-import-test.xlsx"))
    expect(page.get_by_role("alert")).to_contain_text("Meeting created successfully!")
    meeting_code = parse_qs(urlsplit(page.url).query).get("examid", [None])[0]
    assert meeting_code, "The confirmation page did not include a meeting code"
    return str(UUID(meeting_code)), meeting_date


@pytest.fixture
def close_meeting(test_compose, imported_meeting):
    """Move only this test meeting's deadline into the past."""
    meeting_id, _ = imported_meeting

    def close():
        test_compose(
            "exec", "-T", "db", "sh", "-ec",
            'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql -h127.0.0.1 -u"$MYSQL_USER" "$MYSQL_DATABASE" -e "$1"',
            "mysql", f"UPDATE exam SET deadline = '2000-01-01 00:00:00' WHERE examid = '{meeting_id}'",
        )

    return close


@pytest.fixture
def student_password(select_rows, imported_meeting):
    meeting_id, _ = imported_meeting

    def lookup(student_id):
        password, = select_rows(
            f"SELECT password FROM studentexammatch WHERE examid = '{meeting_id}' AND studentid = '{student_id}'"
        )
        return password

    return lookup


def submit_preferences(student: Page, meeting_id, student_id, password, first, second):
    student.goto("studentinput.html")
    student.locator("#code").fill(meeting_id)
    student.locator("#studentid").fill(student_id)
    student.locator("#stupassword").fill(password)
    student.get_by_role("button", name="Submit").click()

    # Pick the slots in reverse so the ranking page must save a change.
    student.locator("#date1").select_option(index=1)
    student.locator("#choose1").select_option(label=second)
    student.locator("#choose2").select_option(label=first)
    student.get_by_role("button", name="Next").click()

    rows = student.locator("#sortable tbody tr")
    expect(rows).to_have_text([second, first])
    rows.last.drag_to(rows.first, target_position={"x": 10, "y": 2})
    expect(rows).to_have_text([first, second])
    student.get_by_role("button", name="Submit").click()
    student.wait_for_url("**/successchoose.html")


@pytest.fixture
def submitted_meeting(new_context, imported_meeting, student_password):
    meeting_id, date = imported_meeting
    first = f"{date}_10:00-10:20"
    second = f"{date}_10:20-10:40"

    for student_id in ["TEST1001", "TEST1002"]:
        # PHP records whole seconds when the form opens. Avoid a tie.
        if student_id == "TEST1002":
            sleep(1)
        student = new_context().new_page()
        submit_preferences(student, meeting_id, student_id, student_password(student_id), first, second)

    return meeting_id, first, second
