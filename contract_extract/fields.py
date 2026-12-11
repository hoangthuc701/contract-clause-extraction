"""The 12 contract fields this project extracts, and where their gold labels live in CUAD.

Definitions are paraphrased from the CUAD v1 category list (CC BY 4.0, The Atticus Project).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    key: str            # name in the model's JSON and in our label files
    cuad: str           # CUAD category column (the clause text)
    cuad_answer: str    # CUAD answer column
    kind: str           # "value" (a parsed answer) or "yesno" (is the clause there?)
    kind_detail: str    # how the value is scored: parties, date, duration, place, yesno
    question: str       # what the model is asked


FIELDS: list[Field] = [
    Field("parties", "Parties", "Parties-Answer", "value", "parties",
          "The two or more parties who signed the contract. Answer: a list of legal names, "
          "without their defined-term aliases."),
    Field("agreement_date", "Agreement Date", "Agreement Date-Answer", "value", "date",
          "The date of the contract: the date the preamble gives ('dated as of', 'made on', "
          "'entered into on'). If the preamble gives none, the latest signature date. Do not "
          "use a separate effective or commencement date unless it is the only date given. "
          "Answer: YYYY-MM-DD."),
    Field("expiration_date", "Expiration Date", "Expiration Date-Answer", "value", "date",
          "The date the initial term ends. If the term is stated as a period (e.g. 'five years "
          "from the Effective Date'), compute the date. If the contract has no end date and runs "
          "until terminated, answer 'perpetual'. Answer: YYYY-MM-DD or 'perpetual'."),
    Field("renewal_term", "Renewal Term", "Renewal Term-Answer", "value", "duration",
          "The renewal term after the initial term ends, including automatic renewals and "
          "renewals one party can trigger by notice. A renewal that needs both parties to agree "
          "is not a renewal term: answer present=false for it. Answer: e.g. '1 year', "
          "'6 months', or 'perpetual' for renewals that continue indefinitely."),
    Field("notice_to_terminate_renewal", "Notice Period To Terminate Renewal",
          "Notice Period To Terminate Renewal- Answer", "value", "duration",
          "The notice a party must give to stop the contract from renewing. Answer: e.g. "
          "'90 days', '3 months'."),
    Field("governing_law", "Governing Law", "Governing Law-Answer", "value", "place",
          "Which state's or country's law governs the contract. Answer: the place name only, "
          "e.g. 'New York', 'England and Wales'."),
    Field("termination_for_convenience", "Termination For Convenience",
          "Termination For Convenience-Answer", "yesno", "yesno",
          "Can a party terminate the contract without cause (for convenience, at will, or "
          "simply by giving notice)?"),
    Field("anti_assignment", "Anti-Assignment", "Anti-Assignment-Answer", "yesno", "yesno",
          "Is consent or notice needed before a party can assign the contract to a third "
          "party?"),
    Field("change_of_control", "Change Of Control", "Change Of Control-Answer", "yesno", "yesno",
          "Does a change of control of a party (merger, acquisition, sale of most assets) give "
          "the other party a right to terminate, or require consent or notice?"),
    Field("cap_on_liability", "Cap On Liability", "Cap On Liability-Answer", "yesno", "yesno",
          "Is liability for breach capped (a maximum amount or a time limit to bring a claim), "
          "or are some damages excluded (e.g. no indirect or consequential damages)?"),
    Field("exclusivity", "Exclusivity", "Exclusivity-Answer", "yesno", "yesno",
          "Is there an exclusive-dealing commitment: buying all requirements from one party, a "
          "ban on selling or licensing to third parties, or a ban on working with others?"),
    Field("non_compete", "Non-Compete", "Non-Compete-Answer", "yesno", "yesno",
          "Is a party restricted from competing with the other party, or from operating in a "
          "certain geography, business or technology sector?"),
]

BY_KEY = {f.key: f for f in FIELDS}
