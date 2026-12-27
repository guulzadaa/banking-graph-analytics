# MTR verification evidence — 27 December 2026

Observed local results (team-provided screenshots; not a test of the future GitHub merge):
- Backend: 27 tests passed, 1 warning (Starlette deprecation), 18 subtests passed in 5.89 s; API tests use isolated SQLite; local development server was run with PostgreSQL.
- Frontend: 10/10 tests passed in ChromeHeadless; Angular build succeeded in 4.730 s, initial bundle 330.93 kB, estimated transfer 87.88 kB.
- Demo user: 5 manual transactions; 400,000 KZT income, 157,000 KZT expenses, 243,000 KZT net cash flow. Halyk Bank + KZT filtering returned 2 records.
- PDF preview: valid synthetic test PDF returned 5 rows, KZT/USD, source page/row; no records saved. Backend regression tests cover rejection cases.
- Second user: empty dashboard, zero transactions. Google sign-in not configured at the demonstrated checkpoint.
- Pending: automated browser smoke test execution, PostgreSQL persistence after restart, Google OAuth live test, review actual work logs, final approved PRs and mtr tag.
- Board snapshot: development/integration tasks In Progress; documentation/report Open. Update issue state after acceptance.
- Actual effort and historical burndown unavailable in supplied evidence. Do not invent time entries. See progress-metrics.md and the submitted report.
