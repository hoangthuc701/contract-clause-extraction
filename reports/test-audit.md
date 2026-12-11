# Test split: every disagreement, checked by hand

Run: `runs/test-occ_claude-haiku-5-5-v2.jsonl`, scored in
[eval-test-occ_claude-haiku-5-5-v2.md](eval-test-occ_claude-haiku-5-5-v2.md). The test split was run once,
after the prompt was frozen on dev. The scorer was not changed after the test run; this file is a second
reading next to it, not a replacement for it.

One reviewer, not a lawyer. Each row was judged from the model's quote, the CUAD label and its spans, and the
CUAD category definition. Categories:

- **label**: the model is right and the CUAD label is wrong or incomplete.
- **scorer**: the model's answer is the label's answer, but the automatic comparison missed it (label string
  that does not parse, "England; Wales" vs "England and Wales", end-date convention).
- **ambiguous**: a reasonable reader could go either way, or the clause sits on the border between two CUAD
  categories. Counted as a model error below, to stay conservative.
- **model**: the model is wrong.

| doc | field | verdict | note | flagged (strict / wide) |
|---|---|---|---|---|
| test-001 | expiration_date | ambiguous | term runs from an event-dependent effective date; model gave no value, label computed one | yes / yes |
| test-001 | termination_for_convenience | ambiguous | quoted clause implies Client may end the deal "for any reason" with a fee | no / yes |
| test-001 | change_of_control | label | "Client is acquired by or is merged with ... another entity" is a change-of-control trigger | no / no |
| test-002 | parties | label | model named the actual franchisee from the addendum; label has the placeholder "Franchisee" | no / no |
| test-002 | agreement_date | label | preamble: "dated as of the Effective Date"; Effective Date is March 21, 2014 | no / yes |
| test-003 | expiration_date | scorer | 20 years from Jan 1 2016: model 2035-12-31, label 2036-01-01 | no / yes |
| test-005 | expiration_date | ambiguous | "may not be terminated except by agreement": model says perpetual, label absent | no / yes |
| test-007 | exclusivity | label | "FCE working exclusively with ExxonMobil during the Term" | no / no |
| test-008 | parties | ambiguous | franchisee is an unnamed placeholder; label lists "Franchisee", model left it out | yes / yes |
| test-008 | expiration_date | model | said present but gave no value (start date blank in the form) | yes / yes |
| test-008 | cap_on_liability | ambiguous | "limited to the recovery of actual damages": a damages exclusion, not a monetary cap | no / no |
| test-011 | parties | ambiguous | label: "Trust Advisors" as a group; model: the named trustees from the signature pages | no / yes |
| test-011 | anti_assignment | label | assignment allowed only with written notice to GWG; CUAD counts a notice requirement | no / yes |
| test-012 | non_compete | label | franchisee may not operate similar centres with third parties in the Territory | no / no |
| test-013 | parties | scorer | model answer is the label's two parties; label string wrapped in parentheses does not parse | no / no |
| test-014 | expiration_date | label | "Agency Agreement Expiration Date ...: October 31, 2006"; label says perpetual | no / no |
| test-015 | exclusivity | ambiguous | label points at a conditional exclusive licence of incorporated items | no / yes |
| test-017 | exclusivity | ambiguous | ban on promoting NetGrocer's competitors: label files it under non-compete, model under exclusivity | no / no |
| test-017 | non_compete | ambiguous | same clause as the row above | no / yes |
| test-019 | parties | scorer | model answer is the label's two parties; label string does not parse | no / no |
| test-019 | termination_for_convenience | ambiguous | PB may terminate on notice, but only inside a funding window | no / no |
| test-020 | exclusivity | ambiguous | termination trigger if Party B works with Didi's competitors; not an exclusivity grant as such | no / yes |
| test-021 | non_compete | ambiguous | label points at "discontinue any Advertisement ... competitive with Client"; weak non-compete | no / yes |
| test-024 | parties | model | left out "Customer", the licensee | yes / yes |
| test-025 | parties | label | escrow agreement has three parties; model named all three, label only the escrow agent | yes / yes |
| test-025 | expiration_date | ambiguous | escrow runs until terminated; model says perpetual, label absent; quote is weak support | no / yes |
| test-025 | governing_law | scorer | "England and Wales" vs label "England; Wales" | no / no |
| test-025 | change_of_control | ambiguous | change of control is a release event for the escrow, not a termination right | yes / yes |
| test-026 | parties | scorer | model lists all seven parties; label string with nested parentheses does not parse | no / no |
| test-027 | governing_law | label | "in accordance with the laws of the State of Florida" is annotated, but the answer cell is empty | no / no |
| test-027 | termination_for_convenience | model | voluntary withdrawal is treated as a breach, not a right to terminate | yes / yes |
| test-027 | cap_on_liability | model | good-faith exculpation between members is not a cap | no / yes |
| test-028 | non_compete | label | endorser may not endorse similar products for others | no / yes |
| test-031 | non_compete | label | "agrees not to manufacture, buy, sell ... any products with the specifications of any of the Products" | no / no |
| test-032 | change_of_control | label | agreement terminates one year after any sale of the Company | no / yes |
| test-032 | cap_on_liability | ambiguous | label points at "not a guarantee" clauses, not a cap | no / yes |
| test-033 | parties | scorer | model answer matches; label has a typo ("Ostenonics") and an extra defined-term item | no / no |
| test-033 | non_compete | label | Conformis may not develop the instruments for any third party until 2032 | no / yes |
| test-034 | expiration_date | model | term ends on fund events, which is not perpetual | no / yes |
| test-035 | termination_for_convenience | model | notice only takes effect at or after the end of the initial term: non-renewal, not convenience | no / yes |
| test-036 | cap_on_liability | ambiguous | exemption clause excludes liability within its scope | no / yes |
| test-037 | expiration_date | ambiguous | 15 years after an in-service date that is not in the text; model said absent | yes / yes |
| test-040 | parties | scorer | model answer matches; label counts the alias "Lloyds" as a third party | no / yes |
| test-041 | expiration_date | model | said present but gave no value (end depends on launch date and impressions) | yes / yes |
| test-041 | exclusivity | ambiguous | ban on competitor advertising: label files it under non-compete, model under exclusivity | no / no |
| test-041 | non_compete | ambiguous | same clause as the row above | no / yes |
| test-042 | expiration_date | model | said present but gave no value (2 years after a launch date not in the text) | yes / yes |
| test-043 | parties | model | answered absent; the issuer is named, the agent is a blank placeholder | yes / yes |
| test-044 | parties | scorer | model answer matches; label string does not parse | no / yes |
| test-046 | parties | scorer | model answer matches; label string does not parse | no / yes |
| test-046 | renewal_term | ambiguous | mPhase may renew "with the written consent of Lucent, which ... shall not be unreasonably withheld"; the v2 prompt rule (no renewals that need both parties) pushed the model to absent | no / no |
| test-047 | expiration_date | model | took a 4-year "Interim Period" for the term | no / yes |
| test-049 | agreement_date | model | took the start of the initial distribution period | yes / yes |
| test-050 | agreement_date | model | picked Sept 17 signature; label has Sept 18 | no / yes |
| test-050 | renewal_term | ambiguous | automatic renewal exists but its length is redacted (***) | yes / yes |
| test-050 | exclusivity | label | Elephant Talk will not provide similar services to any *** in the Netherlands during the term | no / no |
| test-050 | non_compete | ambiguous | same clause as the row above, filed under both categories | no / yes |
| test-051 | parties | label | label misspells "Torvec" as "Torevic"; model matches the contract | no / yes |
| test-051 | exclusivity | label | "no other person or entity has the right to be the exclusive automotive sponsor" | no / yes |
| test-052 | termination_for_convenience | ambiguous | "unless either party provides a thirty-day notice of written termination" sits in the term clause | no / yes |
| test-052 | exclusivity | ambiguous | talent may not endorse competing products: non-compete more than exclusivity | no / no |
| test-053 | termination_for_convenience | label | "Either Party shall have the right to terminate this Agreement with notice" | no / no |
| test-053 | anti_assignment | ambiguous | clause restricts delegation of duties, not assignment | no / yes |
| test-054 | expiration_date | scorer | 3 years from Jan 1 2012: model 2014-12-31, label 2015-01-01 | no / yes |
| test-054 | change_of_control | model | missed termination when the unit-holders sell their interests | no / yes |
| test-055 | parties | label | label misspells "SILICON"; model matches the contract | no / no |
| test-055 | expiration_date | label | effective Jan 1 2009, "established by calendar year and renewed tacitly every year" | no / yes |
| test-055 | change_of_control | label | Customer may cancel on "absorption or fusion of EIT by other companies" | no / no |
| test-057 | termination_for_convenience | model | termination only if sales fall below a threshold | no / yes |
| test-058 | parties | scorer | model answer matches; label string does not parse | no / no |
| test-058 | expiration_date | model | missed the end of the 15th Contract Year | yes / yes |
| test-058 | termination_for_convenience | ambiguous | after year 15 either party may end on 30 days' notice | no / yes |
| test-059 | parties | label | label has the placeholder "Agent"; model named the agent from the signature page | no / no |
| test-060 | non_compete | ambiguous | ban on wearing third-party sportswear without consent: endorsement restriction | no / yes |

## Totals

| verdict | fields |
|---|---|
| label | 21 |
| scorer | 11 |
| ambiguous | 27 |
| model | 15 |
| **all disagreements** | **74** |

| reading | wrong fields | field accuracy (713 scored) |
|---|---|---|
| CUAD labels as given (headline) | 74 | 89.6% |
| after review, ambiguous counted as wrong | 42 | 94.1% |
| after review, clear model errors only | 15 | 97.9% |

The 15 clear model errors fall into a few patterns:

- 5 end dates that depend on an event outside the text: the model said "present" with no usable value, or
  computed from the wrong period.
- 4 termination or liability clauses read too broadly: conditional termination taken as convenience,
  exculpation taken as a cap.
- 2 dates taken from the wrong clause (an interim period, a distribution period).
- 4 misses: two parties (a licensee left out, a named issuer answered absent), the other signature date, a
  termination right tied to a sale of interests.

Review flags on the 15: the strict policy flags 8, and the wide policy (medium confidence too) flags all 15.
The wide policy sends 28.5% of correct fields to a person, which is its cost.
