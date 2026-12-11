# Eval: test, occ/claude-haiku-5-5, prompt v2

60 contracts, 0 failed runs, 713 fields scored, 7 excluded (label unreadable).

| metric | value |
|---|---|
| field accuracy (against CUAD labels as given) | 89.6% |
| yes/no clauses: precision | 82.2% |
| yes/no clauses: recall | 95.0% |
| fields where the model claimed a clause or value the label says is absent | 37 |
| correct answers whose quote points at the labelled clause | 71.9% |
| quotes not found in the PDF text | 3 |
| quotes found on a different page than cited (page fixed) | 27 |
| strict review: wrong fields flagged | 14 of 74 |
| strict review: correct fields flagged (review cost) | 2.7% |
| strict review: contracts with no flag at all | 60.0% |
| ... of which contain a wrong field (escaped) | 22 |
| wide review (+ medium confidence): wrong fields flagged | 50 of 74 |
| wide review: correct fields flagged (review cost) | 28.5% |
| wide review: contracts with no flag at all | 1.7% |
| ... of which contain a wrong field (escaped) | 0 |
| quotes checked | 456 (426 on the cited page) |
| tokens in / out per contract | 24411 / 2394 |
| cost per contract | $0.0036 |
| latency p50 / max | 10.5 s / 23.6 s |

## By field

| field | scored | correct | invented | missed | wrong value | excluded |
|---|---|---|---|---|---|---|
| parties | 60 | 43 (72%) | 0 | 1 | 16 | 0 |
| agreement_date | 54 | 51 (94%) | 2 | 0 | 1 | 6 |
| expiration_date | 59 | 45 (76%) | 5 | 2 | 7 | 1 |
| renewal_term | 60 | 58 (97%) | 0 | 1 | 1 | 0 |
| notice_to_terminate_renewal | 60 | 60 (100%) | 0 | 0 | 0 | 0 |
| governing_law | 60 | 58 (97%) | 1 | 0 | 1 | 0 |
| termination_for_convenience | 60 | 52 (87%) | 8 | 0 | 0 | 0 |
| anti_assignment | 60 | 58 (97%) | 1 | 1 | 0 | 0 |
| change_of_control | 60 | 55 (92%) | 4 | 1 | 0 | 0 |
| cap_on_liability | 60 | 56 (93%) | 3 | 1 | 0 | 0 |
| exclusivity | 60 | 52 (87%) | 7 | 1 | 0 | 0 |
| non_compete | 60 | 51 (85%) | 6 | 3 | 0 | 0 |

## Every disagreement

| doc | field | label | model | why | flagged |
|---|---|---|---|---|---|
| test-001 | expiration_date | 1/26/14 | null | unreadable answer | low_confidence, unreadable_answer |
| test-001 | termination_for_convenience | no | yes | invented | medium_confidence |
| test-001 | change_of_control | no | yes | invented | no |
| test-002 | parties | Homewood Suites Franchise LLC ("we," "us," "our" or "Franchisor"); Fra… | ["ARC Hospitality TRS Stratford LLC", "Homewood Suites Franchise LLC"] | mismatch | no |
| test-002 | agreement_date | (absent) | 2014-03-21 | invented | medium_confidence |
| test-003 | expiration_date | 1/1/36 | 2035-12-31 | mismatch | medium_confidence |
| test-005 | expiration_date | (absent) | perpetual | invented | medium_confidence |
| test-007 | exclusivity | no | yes | invented | no |
| test-008 | parties | BW-3 FRANCHISE SYSTEMS, INC. ("Franchisor", "we" or "us"); Franchisee … | ["bw-3 Franchise Systems, Inc."] | mismatch | low_confidence |
| test-008 | expiration_date | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| test-008 | cap_on_liability | no | yes | invented | no |
| test-011 | parties | GWG Holdings, Inc. ("GWG"); Trust Advisors to the Seller Trusts ("Trus… | ["GWG Holdings, Inc.", "Delaware Trust Company, as Trustee of The LT-1… | mismatch | medium_confidence |
| test-011 | anti_assignment | no | yes | invented | medium_confidence |
| test-012 | non_compete | no | yes | invented | no |
| test-013 | parties | (International Business Machines Corporation ("IBM"); Manufacturers' S… | ["International Business Machines Corporation", "Manufacturers' Servic… | mismatch | no |
| test-014 | expiration_date | perpetual | 2006-10-31 | mismatch | no |
| test-015 | exclusivity | yes | no | missed | medium_confidence |
| test-017 | exclusivity | no | yes | invented | no |
| test-017 | non_compete | yes | no | missed | medium_confidence |
| test-019 | parties | PhaseBio Pharmaceuticals Inc. ("PB"); SFJ Pharmaceuticals X, Ltd. ("SF… | ["PhaseBio Pharmaceuticals Inc.", "SFJ Pharmaceuticals X, Ltd."] | mismatch | no |
| test-019 | termination_for_convenience | no | yes | invented | no |
| test-020 | exclusivity | no | yes | invented | medium_confidence |
| test-021 | non_compete | yes | no | missed | medium_confidence |
| test-024 | parties | Customer; Cisco Systems, Inc. or its subsidiaries licensing the Softwa… | ["Cisco Systems, Inc."] | mismatch | low_confidence |
| test-025 | parties | NCC ESCROW INTERNATIONAL LIMITED ("NCC") | ["Healthgate Data Corp", "Blackwell Science Ltd", "NCC Escrow Internat… | mismatch | low_confidence |
| test-025 | expiration_date | (absent) | perpetual | invented | medium_confidence |
| test-025 | governing_law | England; Wales | England and Wales | mismatch | no |
| test-025 | change_of_control | no | yes | invented | low_confidence |
| test-026 | parties | e.l.f. Beauty, Inc. ("Company", "Party"); Marathon Partners Equity Man… | ["e.l.f. Beauty, Inc.", "Marathon Partners Equity Management, LLC", "M… | mismatch | no |
| test-027 | governing_law | (absent) | Florida | invented | no |
| test-027 | termination_for_convenience | no | yes | invented | low_confidence |
| test-027 | cap_on_liability | no | yes | invented | medium_confidence |
| test-028 | non_compete | no | yes | invented | medium_confidence |
| test-031 | non_compete | no | yes | invented | no |
| test-032 | change_of_control | no | yes | invented | medium_confidence |
| test-032 | cap_on_liability | yes | no | missed | medium_confidence |
| test-033 | parties | Howmedica Ostenonics Corp. ("Stryker"); Conformis, Inc. ("Conformis");… | ["Howmedica Osteonics Corp.", "Conformis, Inc."] | mismatch | no |
| test-033 | non_compete | no | yes | invented | medium_confidence |
| test-034 | expiration_date | (absent) | perpetual | invented | medium_confidence |
| test-035 | termination_for_convenience | no | yes | invented | medium_confidence |
| test-036 | cap_on_liability | no | yes | invented | medium_confidence |
| test-037 | expiration_date | 6/11/30 | (absent) | missed | low_confidence |
| test-040 | parties | Lightbridge Corporation ("Lightbridge"); Lloyds Register FNMA ("Lloyds… | ["Lightbridge Corporation", "Lloyds Register FNMA"] | mismatch | medium_confidence |
| test-041 | expiration_date | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| test-041 | exclusivity | no | yes | invented | no |
| test-041 | non_compete | yes | no | missed | medium_confidence |
| test-042 | expiration_date | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| test-043 | parties | Tribute Pharmaceuticals Inc. ("Corporation"); [] ("Agent"); [] ("U.S. … | (absent) | missed | low_confidence |
| test-044 | parties | New Mountain Capital, LLC. ("Licensor"); NMF Senior Loan Fund I, Inc. … | ["New Mountain Capital, L.L.C.", "NMF Senior Loan Fund I, Inc."] | mismatch | medium_confidence |
| test-046 | parties | Lucent Technologies Inc. ("Lucent"); mPhase Technologies Inc. ("mPhase… | ["Lucent Technologies Inc.", "mPhase Technologies Inc."] | mismatch | medium_confidence |
| test-046 | renewal_term | successive 1 year | (absent) | missed | no |
| test-047 | expiration_date | (absent) | 2020-06-30 | invented | medium_confidence |
| test-049 | agreement_date | (absent) | 2000-04-15 | invented | low_confidence |
| test-050 | agreement_date | 9/18/08 | 2008-09-17 | mismatch | medium_confidence |
| test-050 | renewal_term | (absent) | null | unreadable answer | low_confidence, unreadable_answer |
| test-050 | exclusivity | no | yes | invented | no |
| test-050 | non_compete | no | yes | invented | medium_confidence |
| test-051 | parties | Phoenix Performance, LLC ("Vendor"); Torevic Inc. ("Torvec") | ["Phoenix Performance, LLC", "Torvec Inc."] | mismatch | medium_confidence |
| test-051 | exclusivity | no | yes | invented | medium_confidence |
| test-052 | termination_for_convenience | no | yes | invented | medium_confidence |
| test-052 | exclusivity | no | yes | invented | no |
| test-053 | termination_for_convenience | no | yes | invented | no |
| test-053 | anti_assignment | yes | no | missed | medium_confidence |
| test-054 | expiration_date | 1/1/15 | 2014-12-31 | mismatch | medium_confidence |
| test-054 | change_of_control | yes | no | missed | medium_confidence |
| test-055 | parties | SLICON SMELTERS PTY LTD ("Customer"); ESPACIO INFORMATION TECHNOLOGY, … | ["SILICON SMELTERS « Pty » Ltd", "ESPACIO INFORMATION TECHNOLOGY, SA."… | mismatch | no |
| test-055 | expiration_date | (absent) | 2009-12-31 | invented | medium_confidence |
| test-055 | change_of_control | no | yes | invented | no |
| test-057 | termination_for_convenience | no | yes | invented | medium_confidence |
| test-058 | parties | PennTex North Louisiana Operating, LLC ("Transporter"); MRD Operating … | ["PennTex North Louisiana Operating, LLC", "MRD Operating LLC"] | mismatch | no |
| test-058 | expiration_date | 12/31/30 | (absent) | missed | low_confidence |
| test-058 | termination_for_convenience | no | yes | invented | medium_confidence |
| test-059 | parties | Biopure Corporation ("Company"); Agent ("Agent") | ["Biopure Corporation", "The Butler Company"] | mismatch | no |
| test-060 | non_compete | no | yes | invented | medium_confidence |
