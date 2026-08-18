# Thesis → implementation mapping

A reference for tying the MVP directly back to the proposal, for the
defense panel.

## Specific objectives (Ch. 1.3)

| Objective | How this MVP addresses it |
|---|---|
| Analyze current manual back-office workflows in digital finance & logistics SMEs | The two implemented workflows — invoice/payment reconciliation and KYC/onboarding verification — are the exact processes named in the thesis's scope (Ch. 1.5) as labor-intensive and error-prone (Ch. 1.2) |
| Identify suitable RPA and AI technologies for automating these workflows | OCR (Tesseract) for document digitization, a trained classifier for document typing, and a rules engine for structured decisioning — matching the thesis's Ch. 2.4 discussion of OCR/NLP/ML-enabled RPA, using open-source components per the "affordable" requirement in Ch. 1.2/1.4 |
| Examine challenges and enablers influencing RPA adoption in resource-constrained environments | The exception queue and audit log directly operationalize two challenges named in Ch. 2.7 ("process variability", "data and technology limitations") — the system doesn't assume clean, fully-structured input; it routes uncertain cases to a human rather than failing silently |
| Design a scalable, context-aware AI-driven RPA framework tailored to SME realities | Modular pipeline (`backend/app/services/`): adding a new document type or business rule doesn't require touching the OCR/classification layer. No paid APIs, no GPU, runs on a laptop — see [`ARCHITECTURE.md`](ARCHITECTURE.md) |
| Validate the framework through expert interviews and pilot testing | This MVP is the artifact that pilot testing / expert validation (Appendix E) would be run against — it's built to be demoed and to produce the exact metrics Table 3.1 calls for, from real (synthetic) transaction data rather than mockups |

## Table 3.1 — Key Variables and Measurement Metrics

| Thesis variable | Thesis measurement indicator | Implemented as |
|---|---|---|
| Process Efficiency | Mean turnaround time (minutes) before vs. after RPA | `Avg. turnaround` KPI — real `resolved_at - created_at` deltas vs. a manual-baseline constant. See [`ARCHITECTURE.md`](ARCHITECTURE.md#how-the-dashboard-kpis-are-computed) |
| Cost Reduction | Staff-hours saved per week / estimated KES saved | `Cost saved` / `Staff hours redeployed` KPIs |
| Accuracy | Error rate (%) before vs. after RPA | `Process accuracy` KPI, measured against known ground truth on synthetic documents, and the "Data entry error rate" comparison bar on the dashboard |
| Organizational Readiness | Composite Likert score (1–5) | *Out of scope for this MVP* — this is a survey-instrument variable (Appendix E), not something a software artifact measures directly |
| Change Management | Surveyed perception score | *Out of scope for this MVP* — same as above; the exception queue's human-resolution flow is the operational analogue (staff are redeployed to review work, not eliminated) |
| Technology Maturity | Infrastructure readiness index | *Out of scope for this MVP* — the system's own infrastructure requirements are documented in the [README](../README.md#prerequisites) as evidence of low technology-maturity demands |

The three "out of scope" rows are the survey/interview-based constructs
from the thesis's mixed-methods design (Ch. 3.5.1–3.5.2) — they're
properties of the *organization*, not the *software*, and would be
collected via the questionnaire/interview instruments in Appendix E once
this MVP is piloted with real SMEs.

## Sectors (Ch. 1.5 scope)

- **Digital financial services**: modelled via Zola Pay, a fictional
  pan-African merchant payments platform (business shape modelled on firms
  like Cellulant/Flutterwave) — invoice reconciliation against a
  settlement ledger is exactly the "payment reconciliation" process named
  in Ch. 1.1
- **Logistics**: modelled via the waybill document type (shipment
  tracking fields: route, weight, sender/receiver) — demonstrating the
  framework generalizes to the second named sector without new
  architecture, only a new template + extractor
