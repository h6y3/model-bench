from tasks._quota_workloads import EMAIL, case

TASK = case("T39", "Email: current deadline, not quoted decoy", "email-extraction",
            EMAIL + """Correction: please upload the receipt by 2026-12-11.
The form stays visible after the deadline, but uploads will not count.
> Earlier: Confirm your slot by 2026-12-08.""",
            {"kind": "action_required", "due_date": "2026-12-11", "action": "upload_receipt"})
