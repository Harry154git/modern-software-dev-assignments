from backend.app.services.extract import extract_action_items


# ------------------------------------------------------------------
# Original behaviour (TODO / ACTION prefixes, exclamation marks)
# ------------------------------------------------------------------

def test_todo_and_action_prefixes():
    text = "TODO: write tests\nACTION: review PR\nJust a note"
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Just a note" not in items


def test_exclamation_mark():
    text = "Ship it!\nNot actionable"
    items = extract_action_items(text)
    assert "Ship it!" in items
    assert "Not actionable" not in items


# ------------------------------------------------------------------
# Verb-based detection
# ------------------------------------------------------------------

def test_verb_starting_sentences():
    text = "Update the README\nFix the login bug\nReview the PR\nThis is a plain note"
    items = extract_action_items(text)
    assert "Update the README" in items
    assert "Fix the login bug" in items
    assert "Review the PR" in items
    assert "This is a plain note" not in items


def test_verb_case_insensitive():
    text = "fix the typo\nFIX the other typo"
    items = extract_action_items(text)
    assert "fix the typo" in items
    assert "FIX the other typo" in items


# ------------------------------------------------------------------
# Bullet / list patterns
# ------------------------------------------------------------------

def test_dash_bullets():
    text = "- Update docs\n- Review the diff\n- Some random note"
    items = extract_action_items(text)
    assert "Update docs" in items
    assert "Review the diff" in items
    assert "Some random note" not in items


def test_asterisk_bullets():
    text = "* Fix linting errors\n* Merge feature branch"
    items = extract_action_items(text)
    assert "Fix linting errors" in items
    assert "Merge feature branch" in items


def test_numbered_dot_list():
    text = "1. Deploy to staging\n2. Verify health check\n3. Not an action"
    items = extract_action_items(text)
    assert "Deploy to staging" in items
    assert "Verify health check" in items
    assert "Not an action" not in items


def test_numbered_paren_list():
    text = "1) Assign reviewers\n2) Submit the form"
    items = extract_action_items(text)
    assert "Assign reviewers" in items
    assert "Submit the form" in items


# ------------------------------------------------------------------
# Short / empty lines ignored
# ------------------------------------------------------------------

def test_short_lines_ignored():
    text = "Fix\n\n  \nOK\nUpdate the config file"
    items = extract_action_items(text)
    assert "Update the config file" in items
    # "Fix" and "OK" are too short (<5 chars)
    assert len(items) == 1


def test_empty_input():
    assert extract_action_items("") == []


def test_only_whitespace():
    assert extract_action_items("   \n\n  \t ") == []


# ------------------------------------------------------------------
# Duplicate removal
# ------------------------------------------------------------------

def test_duplicates_removed():
    text = "Fix the bug\nFix the bug\nFix the bug"
    items = extract_action_items(text)
    assert items == ["Fix the bug"]


def test_duplicates_across_formats():
    text = "- Fix the bug\nFix the bug\n* Fix the bug"
    items = extract_action_items(text)
    assert items == ["Fix the bug"]


# ------------------------------------------------------------------
# Whitespace normalisation
# ------------------------------------------------------------------

def test_whitespace_normalised():
    text = "  Fix   the   bug  \n\tUpdate   docs  "
    items = extract_action_items(text)
    assert "Fix the bug" in items
    assert "Update docs" in items


# ------------------------------------------------------------------
# Combined / integration-style
# ------------------------------------------------------------------

def test_mixed_input():
    text = """
    This is a note
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    * Fix the flaky test
    1. Deploy to prod
    Update the changelog
    """.strip()
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Ship it!" in items
    assert "Fix the flaky test" in items
    assert "Deploy to prod" in items
    assert "Update the changelog" in items
    assert "This is a note" not in items
    assert "Not actionable" not in items


