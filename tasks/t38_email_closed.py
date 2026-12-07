from tasks._quota_workloads import EMAIL, case

TASK = case("T38", "Email: resolved update overrides quoted request", "email-extraction",
            EMAIL + """The receipt is already on file. Your case is closed.
No reply is needed.
> Earlier: Upload the receipt by 2026-12-09.""",
            {"kind": "notice", "due_date": None, "action": None})
