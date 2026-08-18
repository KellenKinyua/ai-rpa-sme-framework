# Demo script

Two versions of the same walkthrough — pick the framing that fits your
audience. Start the app per the [README](../README.md#running-it-locally)
and re-run `python -m seed.seed_data` right before either demo so the
numbers are fresh and deterministic.

---

## For the defense panel (~10 minutes)

**Framing**: this is a working artifact of the framework proposed in
Chapter 3, not a mockup — every number is computed from real pipeline runs.

1. **Dashboard** — open with the KPI row and name each one against Table
   3.1 (see [`THESIS_MAPPING.md`](THESIS_MAPPING.md)): "Avg. turnaround is
   process efficiency, Cost saved and Staff hours redeployed are cost
   reduction, Process accuracy is the error-rate variable."
2. **Explain the accuracy measurement before anyone asks.** Point out that
   Process Accuracy isn't a proxy — it's computed by comparing what the
   OCR/extraction pipeline read against the known true field values of the
   synthetic documents (`extraction_accuracy` on each `Document` row). This
   pre-empts the most likely methodology question.
3. **Document Intake** — drag in a sample invoice (`backend/seed/` can
   generate one, or use any of the `backend/data/uploads/*.png` from the
   last seed run) and narrate the pipeline live: OCR confidence appears
   within ~1–2 seconds, then classification, then extracted fields, then a
   status. This demonstrates the system is not pre-scripted.
4. **Invoice Reconciliation** — show a `Blocked` row and read its note
   aloud (e.g. "No matching settlement/PO reference found") — this is the
   rules engine's decision, in plain language, not a black box.
5. **Resolve one exception** live, with a note. Watch the Dashboard's
   Automation rate and Exception queue count change on refresh — this is
   the "employee redeployed to exception handling" mechanic from the
   thesis's justification (Ch. 1.4).
6. **Audit Log** — scroll to show the immutable trail, and connect it to
   the thesis's Ch. 3.8 ethical/compliance considerations and the
   `Data Management Plan` (Appendix G).
7. Close by naming what's *not* in the MVP and why: Organizational
   Readiness / Change Management / Technology Maturity are survey
   constructs (Appendix E), not something software measures — see
   `THESIS_MAPPING.md` for the explicit list.

**Anticipate**: "Is the AI actually doing anything, or is this just
regex?" — answer honestly: classification is a trained model (TF-IDF +
Logistic Regression); extraction is deliberately rule-based so every
decision is auditable, which is a *design choice* the thesis's Ch. 2.7
(challenges) and Ch. 3.7 (validity) sections support — a black-box LLM
call would be harder to validate and more expensive to run for a
cost-sensitive SME.

---

## For a business owner interested in RPA (~5 minutes)

**Framing**: skip the methodology, lead with money and time.

1. **Dashboard first, KPIs only.** "This invoice took 22 minutes to
   process by hand. The bot does it in under 2 seconds when it's a clean
   match — freeing your team's time for the exceptions that actually need
   a human."
2. **Document Intake** — drag in an invoice, let them watch it get read
   and classified in real time. This is the "wow" moment; don't rush it.
3. **Show one Blocked exception** and explain in plain terms: "The bot
   didn't guess — it flagged this because the amount didn't match what's
   on file, and routed it to a person instead of silently posting a wrong
   number." This addresses the trust concern before they raise it.
4. **Resolve it in front of them** — one click, a short note, done. "Your
   team stays in control of anything unusual; the bot only handles the
   routine 70–80%."
5. **Cost saved KPI** — translate directly: "at your transaction volume,
   this is roughly what it's saving per [period]" (the KES figure scales
   with document volume — more volume, more savings, same headcount).
6. Close on adoption cost: no per-document API fees, runs on a standard
   laptop/server, open-source components throughout — there's no vendor
   lock-in or per-seat licensing the way most commercial RPA platforms
   work (this is the gap the thesis's Ch. 1.2/2.7 identifies).

**Anticipate**: "What happens to my staff?" — the honest answer the
dashboard supports: headcount isn't eliminated, the same staff handle a
smaller number of higher-judgment exceptions instead of 100% manual
processing (see the "Staff hours redeployed" KPI, not "Staff hours cut").
