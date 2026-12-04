# Rosie ticket board by person

Every ticket on Problem investigations (Rosie), by person: what each Learning
Analyst has open, completed and waiting on a team.

**No student data is published here.** `data.js` is produced by
`scripts/sanitize.py`, which keeps only an allowlist of fields: ticket number,
campus, status, classification, owning team, dates and staff names. Ticket
titles and Rosie links (which carry the student's name and email) are removed,
and a reporter is shown only when that person is staff. Each row links to the
ticket in Rosie, which needs a Rosie login to read.
