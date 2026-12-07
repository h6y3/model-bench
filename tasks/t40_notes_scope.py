from tasks._quota_workloads import NOTES, case

TASK = case("T40", "Note review: apparent conflict in different scopes", "note-review",
            NOTES + """A1: Policy for preview deployments.
A2: Preview deployments may use a disposable database with no backups.
B1: Policy for production deployments.
B2: Production deployments must use the primary database with daily backups.""",
            {"decision": "distinct", "evidence": ["A2", "B2"]},
            {"decision": "distinct", "evidence": ["A1", "B1"]})
