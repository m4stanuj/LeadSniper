# Interpreting the queue

The offline scorer follows the keyword weights in m4stanuj/LeadSniper at 423474cff8c401c2cae51dce904a09d153591ca1. Each matching substring counts once. Negative signals subtract 20 each. Scores are limited to 0–100. Exact duplicates after lowercasing and whitespace normalization share the first row. Ties retain input order.

For the sample, row 2 scores 100, row 3 scores 45 and includes duplicate 4, and row 1 scores 0. The phrases “how to automate” and “how to” overlap. “No budget” can still score 80. Inspect the source text before making a recommendation. Non-English briefs need manual review.
