# Interpreting the queue

The offline scorer uses transparent substring weights. Each matching phrase counts once. Negative signals are explicit penalties; scores are limited to 0–100. Exact duplicates after lowercasing and whitespace normalization share the first row. Ties retain input order.

A negated budget phrase ("no budget", "without budget", or "budget unavailable") suppresses the positive "budget" signal and applies a -60 penalty. "Unpaid" also applies -60; "exposure only" applies -40; "commission only" applies -30. Other cautionary signals subtract 20 each.

For the sample, row 2 scores 100, row 3 scores 45 and includes duplicate 4, and row 1 scores 0. The phrases "how to automate" and "how to" overlap. Scores remain keyword heuristics, not a validated prediction of buyer intent, budget truth, or payment likelihood. Review context, negation, dates, and scope manually. Non-English briefs need manual review.
