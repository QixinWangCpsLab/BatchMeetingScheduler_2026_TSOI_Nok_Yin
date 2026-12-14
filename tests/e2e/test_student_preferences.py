from time import sleep

from playwright.sync_api import Page, expect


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


def test_student_preferences(page, new_context, imported_meeting, select_rows):
    meeting_id, date = imported_meeting
    first = f"{date}_10:00-10:20"
    second = f"{date}_10:20-10:40"

    for student_id in ["TEST1001", "TEST1002"]:
        # PHP records whole seconds when the form opens. Avoid a tie.
        if student_id == "TEST1002":
            sleep(1)
        password, = select_rows(
            f"SELECT password FROM studentexammatch WHERE examid = '{meeting_id}' AND studentid = '{student_id}'"
        )
        student = new_context().new_page()
        submit_preferences(student, meeting_id, student_id, password, first, second)

    choices = select_rows(f"""
        SELECT p.studentid, p.priority, s.timeslot, p.timestamp
        FROM preference p
        JOIN meetingtimeslots s ON s.examid = p.examid AND s.timeslotid = p.timeslotid
        WHERE p.examid = '{meeting_id}'
        ORDER BY p.studentid, p.priority
    """)
    ranks = []
    timestamps = []
    for row in choices:
        student_id, priority, slot, timestamp = row.split("\t")
        ranks.append((student_id, priority, slot))
        timestamps.append(int(timestamp))

    assert ranks == [
        ("TEST1001", "1", first),
        ("TEST1001", "2", second),
        ("TEST1002", "1", first),
        ("TEST1002", "2", second),
    ]
    assert max(timestamps[:2]) < min(timestamps[2:])

    # The teacher's confirmation page also shows the submission count.
    page.reload()
    count = page.locator('h5:has-text("Student who have made a choice") + h1')
    expect(count).to_have_text("2/2")
