# Supervisor Feedback and Responses

## Supervisor

Almas Myrzakhmetov.

## General Feedback

The supervisor reviewed the project deliverables and considers
the scope well bounded and the requirements, verification plan
and risk register detailed and verifiable.

The strongest parts of the project are:

- Accounting rules for multiple currencies.
- Duplicate transaction handling.
- Internal transfer handling.
- Spreadsheet-based evaluation baseline.

## Supervisor Comments and Responses

| Supervisor Comment | Response | Status |
|---|---|---|
| Justify the PDF extraction library selection through a comparison of alternatives. | Compared pdfplumber, pypdf and PyMuPDF in ADR-001. Tested pdfplumber and pypdf using synthetic PDF fixtures. All 13 automated tests passed. | Partially addressed |
| Justify the selection of the LLM provider. | Defined comparison criteria for OpenAI, Claude and Gemini in ADR-003, considering accuracy, cost, latency and privacy. | Provider evaluation planned |
| Complete the reference list and provide a more detailed critical literature analysis. | Updated PA2 references and documented technology alternatives and trade-offs. | Further literature review planned |

## Follow-up Actions

- Evaluate PDF extraction using redacted real bank statements.
- Confirm supported bank statement layouts.
- Compare LLM providers using predefined evaluation criteria.
- Expand the critical analysis in the literature review.
- Confirm applicable national requirements with the supervisor.

## YouTrack Evidence

Issue: BOA-16 — Collect Supervisor Feedback.

Assignee: Inabat Medetkyzy.

State: Done.

The supervisor feedback has been collected and documented.
Further technical validation and literature review improvements
remain planned.
