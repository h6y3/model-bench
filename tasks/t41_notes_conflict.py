from tasks._quota_workloads import NOTES, case

TASK = case("T41", "Note review: conflicting active policies", "note-review",
            NOTES + """A1: Standard incident response. Last reviewed May 2.
A2: Active rule: page the on-call engineer for any production outage over two minutes.
B1: Standard incident response. Last reviewed May 2.
B2: Active rule: never page the on-call engineer for a production outage under ten minutes.""",
            {"decision": "conflict", "evidence": ["A2", "B2"]})
