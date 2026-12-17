from playwright.sync_api import expect


def test_student_preferences(page, submitted_meeting, select_rows):
    meeting_id, first, second = submitted_meeting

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
