# MTR live demonstration and evidence checklist
1. Start PostgreSQL, migrate; start backend and frontend. Show /api/health, live browser and Swagger.
2. Register synthetic user, log out, log in again; separately demonstrate configured Google sign-in. Verify invalid password and expired/logout session rejection.
3. Add a KZT bank account and USD cash wallet. Add income 10000.00 KZT and expense 3500.00 KZT; dashboard net 6500.00 KZT. Add USD amount 20.00; it must not appear in KZT totals.
4. Edit expense, combine account/currency/direction/search/date filters; reset and delete a manual transaction. Refresh. Restart backend with PostgreSQL and verify surviving data.
5. Upload synthetic valid.pdf and show preview; invalid, encrypted, unsupported, textless files fail. Verify saved transaction count does not change. State real bank formats are not yet supported.
6. Sign in as a second test user; empty transaction/account lists and foreign-owned data access denied. Do not show tokens or passwords during recording.
7. Run backend tests, frontend build/test and browser smoke test. Capture actual console output, screenshots, YouTrack board, PRs and commit IDs. Demo and test results not considered completed until actually run.
8. Inabat explains DB, security, parser and tests; Gulzada explains UI, API connection, filters and progress metrics. Both explain limitations and future scope.

## Evidence status
See verification-results.md for the actual 27 December 2026 checkpoint. The checklist above is a demo/test plan; items not verified remain pending.

