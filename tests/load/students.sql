-- Seed one meeting in the fresh load test database.
INSERT INTO exam
    (examid, title, subject, teacher, duration, deadline, datechoicenum, slotchoicenum, password, roundindex)
VALUES ('load-test', 'Load test', 'Capstone', 'Test teacher', 20, NOW() + INTERVAL 7 DAY, 1, 2, 'test-only', 1);

SET @day = CURRENT_DATE + INTERVAL 14 DAY;
INSERT INTO meetingdate (dateid, examid, date) VALUES (1, 'load-test', @day);
INSERT INTO meetingtimeslots (timeslotid, examid, timeslot, dateid, scheduled) VALUES
    (1, 'load-test', CONCAT(@day, '_10:00-10:20'), 1, 0),
    (2, 'load-test', CONCAT(@day, '_10:20-10:40'), 1, 0);

INSERT INTO studentexammatch (examid, studentid, password, scheduled)
SELECT 'load-test', CONCAT('TEST', n), 'test-only', 0
FROM (SELECT 1 AS n UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
      UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8
      UNION ALL SELECT 9 UNION ALL SELECT 10) AS students;
