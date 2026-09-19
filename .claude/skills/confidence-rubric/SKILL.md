---
name: confidence-rubric
description: What counts as high, medium, or low confidence when the bill parser (or any future decision-loop agent) scores its own extraction. Reference this when writing or tuning an agent prompt's confidence guidance, or when deciding whether the thresholds in app/services/bill_parser_service.py still hold.
---

# Confidence rubric

Bands (see `HIGH_CONFIDENCE_THRESHOLD` / `LOW_CONFIDENCE_FLOOR` in
`app/services/bill_parser_service.py` - these numbers are the single source of truth, this
file explains *why* those specific numbers):

- **`>= 0.80` (high)** — act automatically. Every key field is legible and the amounts
  reconcile (line items sum to the stated total, tax + subtotal = total, etc.).
- **`0.50 - 0.80` (medium)** — retry with a different approach (currently: escalate from
  Haiku to Sonnet) before accepting or giving up.
- **`< 0.50` (low)**, still true after the retry — don't guess. Surface for human attention
  (currently: `status = flagged`) rather than storing an unreliable extraction as if it
  succeeded. Real elicitation (pausing to ask the user directly) is Phase 3, not built yet.

## Needs re-validation (2026-08-21) — partially done

The parser was switched from Claude (native PDF reading) to free-tier/paid models via
OpenRouter, fed locally-extracted text instead of the PDF itself
(`app/services/pdf_extraction.py`, `roadmap.md` Part 3). The original table below was measured
against Claude's calibration - a different model, on extracted text rather than a native PDF,
scores confidence differently on the same bills, confirmed below. `Invoice1.pdf`/`Invoice4.pdf`
haven't been re-run through the new pipeline yet - don't assume their old Claude-era numbers
still hold.

## OpenRouter-era live run (2026-08-21) — `Invoice2.pdf`, `Invoice3.pdf` only

Live run (not mocked) through the actual app code, `parser_model=openai/gpt-oss-120b`,
`parser_retry_model=nvidia/nemotron-3-super-120b-a12b:free`:

| Bill | Extraction method | 1st pass (gpt-oss-120b) | Retry (nemotron-3) | Outcome |
|---|---|---|---|---|
| `Invoice3.pdf` | direct (1411 chars) | 0.68, medium | 0.95, high | Resolved - retry genuinely rescued it. 10 line items, totals reconcile. |
| `Invoice2.pdf` | ocr (915 chars, confirmed scanned/image-only PDF) | 0.62, medium | 0.60, medium (still >= 0.50 floor) | Resolved, but barely - OCR noise degraded both attempts similarly, not a clean rescue. Address/some line items partially garbled in both passes. |

This is the first real (non-mocked) example of the retry branch actually **succeeding** at
rescuing a bill (`Invoice3.pdf`) - the Claude-era table above never demonstrated that, only
mocked tests did. `Invoice2.pdf` is a genuine borderline case: the retry model didn't do
meaningfully better on genuinely noisy OCR text, which is a realistic and correct outcome, not
a bug.

## Where these numbers came from (Claude-era baseline)

Originally prototyped in `notebooks/billsense_agent.ipynb` on a single bill as a working
guess. Confirmed against a real run of all 4 sample bills in `data/` through the actual
`app/services/bill_parser_service.py` code (not the notebook) on 2026-08-20, back when the
parser called Claude directly:

| Bill | Confidence (Haiku, 1st pass) | Band | What made it that confidence |
|---|---|---|---|
| `Invoice2.pdf` | 0.80-0.88 (varied slightly between runs - LLM output isn't perfectly deterministic) | High | Clean POS receipt, amounts reconcile, minor date-format ambiguity only |
| `Invoice3.pdf` | 0.95 | High | All fields legible, VAT breakdown verified, amounts reconcile exactly |
| `Invoice4.pdf` | 0.95 | High | Single-transaction POS receipt, payment method explicit, amounts reconcile |
| `Invoice1.pdf` | 0.55 | Medium → retried | Vendor name, addresses, and line-item descriptions are garbled/placeholder-looking, but the two numeric totals happen to reconcile |

## The one real finding worth knowing before touching these thresholds

`Invoice1.pdf` is the only one of the 4 samples that landed in the retry band on the first
pass - and the Sonnet retry did **not** rescue it. Sonnet actually scored it *lower*
(0.35, not 0.55), correctly recognizing the document as more unreliable than Haiku initially
judged (blank line-item descriptions, gibberish vendor name "bfzfergt") rather than being
talked into a false positive. It ended unresolved (`status = flagged`), which is the correct
outcome per `/CLAUDE.md` non-negotiable #4 ("never guess silently") for what looks like
deliberately corrupted/placeholder test data - not a bug in the retry logic.

**Consequence:** none of the 4 real samples currently demonstrate the retry branch
*succeeding* (rescuing a bill that was genuinely recoverable but needed a stronger model) -
only the mocked test suite (`tests/test_bill_upload.py`) proves that code path works. To
properly validate the retry branch's value with real data, the test set needs a bill that's
messy in a *recoverable* way (blurry scan, unusual layout, handwriting) rather than
`Invoice1.pdf`'s essentially-corrupted placeholder data. Add one before trusting these
thresholds as final - 4 samples, 3 of them cleanly high-confidence, is also thinner than the
5-10 varied bills this rubric is meant to be calibrated against.
