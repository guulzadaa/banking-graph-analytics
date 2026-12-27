# MTR risk update (draft; compare with PA2 register)

| Risk | Probability | Impact | Mitigation / current evidence | Owner |
|---|---|---|---|---|
| PDF layout variation | High | High | Synthetic-only parser; real layouts later; 13 parser tests passed within 27-test backend suite | Inabat |
| Scanned/encrypted/malformed PDF | Medium | High | Reject unsupported inputs, temporary storage; API/parser test suite passed; broader acceptance remains planned | Inabat |
| Currency precision | Medium | High | Decimal, Numeric(18,2) and separate currency totals; API/parser test suite passed; broader acceptance remains planned | Inabat |
| Duplicates/internal transfers | High | High | No automatic reconciliation in MTR; later review workflow | Inabat |
| Data access leakage | Medium | High | Ownership query, hashed sessions; two-user dashboard and ownership tests passed; production review pending | Inabat |
| Google OAuth setup | High | Medium | External client required; keep email login; actual Google test pending | Inabat |
| PostgreSQL setup/migrations | Medium | High | Alembic and local Docker; verify durable data after restart | Inabat |
| API integration mismatch | Medium | High | Contract, frontend tests and manual integration verified; automated E2E pending | Both |
| Sensitive data in commits | Medium | High | Synthetic fixtures only; ignore secrets and databases | Both |
| LLM hallucination/privacy | High | High | Not connected in MTR; evaluate providers and evidence restriction later | Inabat |
| Schedule overrun | High | High | Prioritize integrated core, no fabricated completion; report deadline mismatch | Both |
| Accessibility/usability | Medium | Medium | Labels, responsive layout; keyboard/browser testing pending | Gulzada |
| Dependency setup | High | High | Document versions and commands; record actual install/build | Both |
| Missing evidence | Medium | High | Actual board, logs, PRs and tagged commit after verification | Both |

