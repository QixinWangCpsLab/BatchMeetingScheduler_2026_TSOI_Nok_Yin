import http from 'k6/http';
import { check } from 'k6';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
    http_req_failed: ['rate==0'],
  },
};

export default function () {
  const response = http.get('http://web/testwsqlnew/index.html');
  check(response, {
    'HTTP status is 200': (r) => r.status === 200,
    'Homepage title is present': (r) => r.body.includes('PolyU reservation system'),
  });
}
