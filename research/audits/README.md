# Case-report audits

`case_audit.md` / `.json` hold aggregate openFDA counts for every open `review:`
item on the research agenda: reporter type, indication, other drugs, other
reactions, sex and year. No individual report is stored. They are inputs for a
review, not findings. Not medical advice.

Written by `python research/templates/faers_case_audit.py`, which the weekly
workflow runs after the agenda is updated (and `case-audit.yml` runs on demand).

`review_*.md` files record a decision on a review item, with the counts it rested
on, because the weekly audit drops an item once it is closed.
