# SRS (planned acceptance tests)
| ID | Requirement | P | Acceptance | Test |
| --- | --- | --- | --- | --- |
| FR-01 | Authentication | M | Email/password and Google login; invalid/cancelled login denied; logout revokes session; no automatic email-only linking. | AT-F01 |
| FR-02 | Accounts/wallets | M | Own records only; currency locked after transactions. | AT-F02 |
| FR-03 | Manual CRUD | M | Valid date, direction, amount, currency; edits update totals. | AT-F03 |
| FR-04 | Categories | M | Create/assign categories; summaries update. | AT-F04 |
| FR-05 | PDF import | M | Three agreed layouts match verified rows and fields. | AT-F05 |
| FR-06 | Upload validation | M | Reject invalid, scanned, encrypted or unsupported PDF; no partial batch. | AT-F06 |
| FR-07 | Source references | M | Import ID/page/row retained; imported values immutable. | AT-F07 |
| FR-08 | Delete import | S | Confirm deletes only batch; cancel changes nothing. | AT-F08 |
| FR-09 | Duplicates | M | Confirm/reverse; confirmed duplicates count once; warn unresolved. | AT-F09 |
| FR-10 | Search/filter | M | Combined filters and sorting match reference rows. | AT-F10 |
| FR-11 | Summaries | M | Exact per-currency incoming/outgoing and income/expense totals. | AT-F11 |
| FR-12 | Internal transfers | M | Confirm equal opposite same-currency pair; exclude from income/expenses; undo. | AT-F12 |
| FR-13 | Directed graph | M | Reference nodes/edges; no name-only identity merge. | AT-F13 |
| FR-14 | Graph inspection | M | Edge amount/count/records match; disclose excluded rows. | AT-F14 |
| FR-15 | Read-only chat | M | Backend-calculated answer; no arbitrary SQL or writes. | AT-F15 |
| FR-16 | Evidence | M | Open exact supporting rows; mark stale answers. | AT-F16 |
| FR-17 | Limitations | M | Clarify ambiguity; explain missing data/failure; no invented values. | AT-F17 |
| FR-18 | Chat languages | M | Seven scenarios in KZ/RU/EN give same values. | AT-F18 |
| ID | Requirement | P | Acceptance | Test |
| --- | --- | --- | --- | --- |
| NFR-01 | Access control | M | Other-user and unauthenticated requests denied. | AT-N01 |
| NFR-02 | Security | M | Password hashing, expired sessions denied; no secrets; HTTPS. | AT-N02 |
| NFR-03 | File privacy | M | Private generated filenames; traversal denied; delete within 24 h. | AT-N03 |
| NFR-04 | AI privacy | M | Allowlist only; no raw PDF/full IDs; notice before use. | AT-N04 |
| NFR-05 | Accuracy | M | Exact decimal totals; consistent table/dashboard/graph/chat. | AT-N05 |
| NFR-06 | Import speed | M | Five runs/layout each ≤30 s, upload-to-result. | AT-N06 |
| NFR-07 | UI speed | M | ≥19/20 actions ≤2 s table/dashboard; ≤5 s graph. | AT-N07 |
| NFR-08 | Chat reliability | M | Timeout feedback/retry ≤30 s; other views usable. | AT-N08 |
| NFR-09 | Import reliability | M | No partial batch; repeat request idempotent. | AT-N09 |
| NFR-10 | Desktop usability | M | Chrome/Firefox 1366×768; keyboard labels and errors. | AT-N10 |
| NFR-11 | Mobile | S | 390×844: login, edit, summaries/chat accessible. | AT-N11 |
| NFR-12 | UI languages | S | KZ/RU/EN switching retains form values and filters. | AT-N12 |
| NFR-13 | Reproducibility | M | Peer installs, configures and runs tests with safe fixtures. | AT-N13 |
