# M5-T04: Root Classification (MSA, all rules unverified)

Code: backend/app/root_pattern/classification.py and backend/app/schemas/root_classification.py. Not wired into the API or the engine registry.
Evidence: owner-supplied Developer Source of Truth, Section 5 (secondary summary of Ryding, no printed pages), plus labelled engineering assumptions.

| Rule | Meaning | Evidence |
|---|---|---|
| RC-01 | Sound: no weak or hamza radical; for 3 radicals C2 differs from C3 | source (secondary) |
| RC-02 | Assimilated: C1 is waw or ya | source (secondary) |
| RC-03 | Hollow: C2 is waw or ya | source (secondary) |
| RC-04 | Defective: C3 is waw or ya | source (secondary) |
| RC-05 | Geminate: C2 equals C3 | source (secondary) |
| RC-06 | Hamzated: any hamza or hamza-seat radical, identity kept | source (secondary) |
| RC-07 | Two or more weak radicals map to doubly_weak | engineering assumption |
| RC-08 | Other combinations: unclassified, is_mixed true, see properties | engineering assumption |
| RC-09 | Alif, alif maqsura, ta marbuta, alif madda, alif wasla rejected as radicals | engineering assumption |
| RC-10 | Quadriliteral: only weak and hamza positions recorded; weak stays unclassified | engineering assumption |

Behaviors: radicals are never changed; no alternation rules; a classification does not show that any word exists.
Open questions: add a "mixed" value to RootClass instead of unclassified plus is_mixed? Are RC-07 and RC-09 acceptable? What supplied source defines classes for quadriliterals? Hamza-seat handling in roots needs a source.