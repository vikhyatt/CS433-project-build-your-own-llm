"""Current submission identity and intentionally strict historical admission."""
from scripts.verify_submission import check_sources
from scripts.sft_followup_study import assert_native_sources


def assert_submission_and_historical_boundary(testcase):
    # The final recipe changes three permitted files relative to the Dec3 control.
    # Its current identity must pass; importing it into that frozen study must fail.
    # No production gate or historical source hash is replaced.
    check_sources()
    with testcase.assertRaisesRegex(ValueError, "differs from control"):
        assert_native_sources()
