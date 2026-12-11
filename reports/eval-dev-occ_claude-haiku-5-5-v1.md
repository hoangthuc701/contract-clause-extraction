# Eval: dev, occ/claude-haiku-5-5, prompt v1

30 contracts, 0 failed runs, 356 fields scored, 4 excluded (label unreadable).

| metric | value |
|---|---|
| field accuracy (against CUAD labels as given) | 91.3% |
| yes/no clauses: precision | 87.8% |
| yes/no clauses: recall | 94.5% |
| fields where the model claimed a clause or value the label says is absent | 16 |
| correct answers whose quote points at the labelled clause | 80.2% |
| quotes not found in the PDF text | 1 |
| quotes found on a different page than cited (page fixed) | 23 |
| strict review: wrong fields flagged | 4 of 31 |
| strict review: correct fields flagged (review cost) | 1.8% |
| strict review: contracts with no flag at all | 60.0% |
| ... of which contain a wrong field (escaped) | 12 |
| wide review (+ medium confidence): wrong fields flagged | 25 of 31 |
| wide review: correct fields flagged (review cost) | 26.2% |
| wide review: contracts with no flag at all | 0.0% |
| ... of which contain a wrong field (escaped) | 0 |
| quotes checked | 259 (235 on the cited page) |
| tokens in / out per contract | 25692 / 2654 |
| cost per contract | $0.0039 |
| latency p50 / max | 10.600000000000001 s / 20.2 s |

## By field

| field | scored | correct | invented | missed | wrong value | excluded |
|---|---|---|---|---|---|---|
| parties | 30 | 26 (87%) | 0 | 0 | 4 | 0 |
| agreement_date | 27 | 26 (96%) | 0 | 0 | 1 | 3 |
| expiration_date | 29 | 22 (76%) | 3 | 0 | 4 | 1 |
| renewal_term | 30 | 29 (97%) | 1 | 0 | 0 | 0 |
| notice_to_terminate_renewal | 30 | 29 (97%) | 0 | 1 | 0 | 0 |
| governing_law | 30 | 30 (100%) | 0 | 0 | 0 | 0 |
| termination_for_convenience | 30 | 27 (90%) | 3 | 0 | 0 | 0 |
| anti_assignment | 30 | 29 (97%) | 0 | 1 | 0 | 0 |
| change_of_control | 30 | 27 (90%) | 2 | 1 | 0 | 0 |
| cap_on_liability | 30 | 30 (100%) | 0 | 0 | 0 | 0 |
| exclusivity | 30 | 24 (80%) | 5 | 1 | 0 | 0 |
| non_compete | 30 | 26 (87%) | 2 | 2 | 0 | 0 |

## Every disagreement

| doc | field | label | model | why | flagged |
|---|---|---|---|---|---|
| dev-001 | change_of_control | no | yes | invented | medium_confidence |
| dev-002 | non_compete | no | yes | invented | no |
| dev-003 | agreement_date | 7/7/98 | 1998-07-01 | mismatch | medium_confidence |
| dev-003 | expiration_date | perpetual | 1999-07-01 | mismatch | medium_confidence |
| dev-003 | exclusivity | no | yes | invented | medium_confidence |
| dev-004 | exclusivity | no | yes | invented | medium_confidence |
| dev-004 | non_compete | yes | no | missed | medium_confidence |
| dev-006 | expiration_date | (absent) | 2019-01-10 | invented | medium_confidence |
| dev-007 | termination_for_convenience | no | yes | invented | medium_confidence |
| dev-008 | expiration_date | (absent) | perpetual | invented | medium_confidence |
| dev-009 | renewal_term | (absent) | 1 year | invented | medium_confidence |
| dev-009 | exclusivity | yes | no | missed | no |
| dev-011 | exclusivity | no | yes | invented | medium_confidence |
| dev-013 | expiration_date | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| dev-014 | parties | ABS Telecom plc; AT&T Corp.; BARAK I.T.C; BC TEL; Belgacom S.A.; BellS… | ["ABS Telecom plc", "AT&T Corp.", "BARAK I.T.C", "BC TEL", "Belgacom S… | mismatch | medium_confidence |
| dev-014 | expiration_date | 9/2/23 | 2025-12-15 | mismatch | low_confidence |
| dev-014 | change_of_control | yes | no | missed | no |
| dev-015 | termination_for_convenience | no | yes | invented | medium_confidence |
| dev-016 | expiration_date | (absent) | perpetual | invented | medium_confidence |
| dev-017 | termination_for_convenience | no | yes | invented | medium_confidence |
| dev-018 | parties | Meet Group, Inc. ("Company"); HARVEST SMALL CAP PARTNERS MASTER, LTD (… | ["The Meet Group, Inc.", "Harvest Small Cap Partners Master, Ltd.", "H… | mismatch | no |
| dev-020 | notice_to_terminate_renewal | 60 days | (absent) | missed | no |
| dev-022 | change_of_control | no | yes | invented | quote_not_found, medium_confidence |
| dev-022 | exclusivity | no | yes | invented | medium_confidence |
| dev-022 | non_compete | yes | no | missed | medium_confidence |
| dev-025 | non_compete | no | yes | invented | medium_confidence |
| dev-027 | parties | National Football League Alumni - Northern America Chapter ("NFLA-NC")… | ["Food For Athletes, Inc.", "Gridiron BioNutrients", "National Footbal… | mismatch | medium_confidence |
| dev-027 | anti_assignment | yes | no | missed | medium_confidence |
| dev-028 | parties | BP America Production Company ("BP"); True North Energy Corp. ("Compan… | ["BP AMERICA PRODUCTION COMPANY", "TRUE NORTH ENERGY CORP."] | mismatch | no |
| dev-028 | expiration_date | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| dev-029 | exclusivity | no | yes | invented | medium_confidence |
