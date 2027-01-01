import http from 'k6/http';
import { check } from 'k6';

const site = 'http://web/testwsqlnew/';

export const options = {
  scenarios: {
    students: { executor: 'per-vu-iterations', vus: 10, iterations: 1 },
  },
  thresholds: {
    checks: ['rate==1'],
    http_req_failed: ['rate==0'],
    iterations: ['count==10'],
  },
};

export default function () {
  const student = { examid: 'load-test', studentid: `TEST${__VU}` };
  const form = http.post(site + 'chooseform.php', {
    ...student,
    stupassword: 'test-only',
    date1: 1,
    choose1: 2,
    choose2: 1,
    timestamp: Math.floor(Date.now() / 1000),
  });

  const ready = check(form, {
    'Ranking page opened': (r) => r.status === 200 && r.html().find('#sortable').size() === 1,
  });
  if (!ready) return;

  // Move slot 1 above slot 2, as in the browser test.
  const result = http.post(site + 'timeslotsequence.php', {
    ...student,
    updated: 1,
    'positions[0][0]': 2,
    'positions[0][1]': 2,
    'positions[1][0]': 1,
    'positions[1][1]': 1,
    timestamp: Math.floor(Date.now() / 1000),
  });
  check(result, {
    'Ranking saved': (r) => r.status === 200 && r.body.trim() === 'success',
  });
}
