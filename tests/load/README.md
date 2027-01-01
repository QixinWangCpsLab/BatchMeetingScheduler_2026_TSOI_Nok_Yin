# k6 tests

Run from the repository root with Bash, OpenSSL and Docker Compose.

## Homepage smoke test

```bash
bash tests/load/run.sh
```

The script starts a separate Compose project with a fresh database and
temporary passwords. Docker runs k6, so no local k6 installation is needed.
One virtual user requests the homepage once. The test fails if the request
fails, the status is not 200 or the page title is missing.

Read the checks in the terminal. This test confirms that k6 can reach the
site. It does not measure capacity or exercise student submissions.
The script removes its test containers, network, web image and database
volume on exit. Docker can reuse the downloaded k6 image.

## Concurrent student submissions

```bash
bash tests/load/run.sh submissions
```

The script loads one meeting, two slots and ten fake students into the
temporary database. k6 starts ten virtual users, each with a different
student ID and one iteration. Each user posts the preference form, follows
the redirect to the ranking page and reverses the order of the two slots.

The run requires ten completed iterations, all HTTP checks to pass and no
failed requests. The script then checks MySQL for exactly 20 preference
rows. All ten students must rank 10:00 first and 10:20 second. A mismatch
makes the script exit with an error.

This is a short HTTP test. It skips browser login and allocation. It does
not establish the maximum number of users the system can support.
