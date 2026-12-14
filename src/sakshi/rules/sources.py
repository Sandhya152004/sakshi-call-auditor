"""Rule ids and official source links cited by the deterministic rules.

The ids follow the rules-catalog format `<source_id>/<paragraph>` (docs/rules_catalog.md). The
source ids match kb/sources.yaml as filled in on branch feat/kb-bm25 (PR #3). Until that branch is
merged and the catalog rows exist, treat these ids as provisional (see ADR-0017).
"""

from __future__ import annotations

# RBI circular RBI/2022-23/108, DOR.ORG.REC.65/21.04.158/2022-23, 12 August 2022:
# "Outsourcing of Financial Services - Responsibilities of regulated entities employing
# Recovery Agents". Para 2 bars intimidation or harassment of any kind, verbal or physical,
# including intruding on the privacy of family members, referees and friends, public
# humiliation, threatening and/or anonymous calls, persistently calling the borrower (footnote 1:
# "For example- calling repeatedly"), calls before 8 a.m. / after 7 p.m., and false or misleading
# representations. Checked on the official page on 2026-12-15. It gives no number of calls.
RBI_2022_CIRCULAR_ID = "rbi-2022-recovery-agents-circular"
RBI_2022_CIRCULAR_URL = "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12378&Mode=0"
RBI_2022_PARA_2 = f"{RBI_2022_CIRCULAR_ID}/para-2"

# From 1 January 2027 the 2026 amendment directions (for commercial banks: RBI/2026-27/223,
# paras 454Y and 454Z; NBFCs: paras 100Y and 100Z) carry the same prohibitions. Choosing the
# rule version by call date and lender category is catalog work (requirements FR-5), not done here.
