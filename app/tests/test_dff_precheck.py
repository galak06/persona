"""Tests for lib/dff_precheck.py -- the DogFoodAndFun draft gate. Pure, no network."""
# ruff: noqa: S101

from __future__ import annotations

from lib.dff_precheck import ingredient_lines, precheck, revision

DISCLOSURE = (
    "<div><strong>Affiliate Disclosure:</strong> This post may contain affiliate links.</div>"
)
SOURCE = '<p>See the <a href="https://www.fda.gov/x">FDA notice</a>.</p>'
META = "Apple oat dog treats with three ingredients, cost per treat, and how long they keep, from an engineer who reads every label."


def _recipe(ingredients: list[str], extra: str = "") -> str:
    items = "".join(f"<li>{i}</li>" for i in ingredients)
    return f"{DISCLOSURE}<h2>Ingredients</h2><ul>{items}</ul><h2>Steps</h2><ol><li>Bake.</li></ol>{SOURCE}{extra}"


def test_clean_recipe_passes() -> None:
    result = precheck(
        "Apple Oat Dog Treats: An Engineer's Recipe",
        _recipe(["1 cup oats", "1 apple, cored"]),
        META,
    )
    assert result.passed, result.failures


def test_toxic_ingredient_fails() -> None:
    result = precheck("Treats", _recipe(["1 cup oats", "2 tbsp raisins"]), META)
    assert not result.passed
    assert any("raisin" in f for f in result.failures)


def test_toxin_mentioned_in_prose_only_does_not_fail() -> None:
    content = _recipe(["1 cup oats"], "<p>Never add garlic or xylitol to dog treats.</p>")
    assert precheck("Treats", content, META).passed


def test_salt_is_a_warning_not_a_failure() -> None:
    result = precheck("Treats", _recipe(["1 cup oats", "1 tsp salt"]), META)
    assert result.passed
    assert any("salt" in w for w in result.warnings)


def test_ingredient_lines_stop_at_next_heading() -> None:
    lines = ingredient_lines(_recipe(["oats"]))
    assert lines == ["oats"]


def test_banned_voice_phrases_fail() -> None:
    result = precheck("The Ultimate Guide to Kibble", _recipe(["oats"]), META)
    assert any("Ultimate Guide" in f for f in result.failures)


def test_bible_reference_fails() -> None:
    result = precheck("Treats", _recipe(["oats"], "<p>Proverbs 12:10 says...</p>"), META)
    assert any("religious" in f for f in result.failures)


def test_credential_claim_fails() -> None:
    result = precheck(
        "Treats", _recipe(["oats"], "<p>As a dog nutrition expert, I recommend this.</p>"), META
    )
    assert any("credential" in f or "claim" in f for f in result.failures)


def test_ai_alt_text_fails() -> None:
    result = precheck(
        "Treats", _recipe(["oats"], '<img src="a.jpg" alt="Gemini generated dog">'), META
    )
    assert any("alt text" in f for f in result.failures)


def test_scraper_float_amount_fails() -> None:
    result = precheck("Treats", _recipe(["0.33333334326744 cup flour"]), META)
    assert any("float" in f for f in result.failures)


def test_invented_test_claim_is_warned() -> None:
    result = precheck(
        "Treats",
        _recipe(["oats"], "<p>Our nine-week crossover trial showed a 31% increase.</p>"),
        META,
    )
    assert any("crossover" in w for w in result.warnings)
    assert any("percentage" in w for w in result.warnings)


def test_missing_disclosure_fails() -> None:
    content = _recipe(["oats"]).replace(DISCLOSURE, "")
    assert any("disclosure" in f for f in precheck("Treats", content, META).failures)


def test_long_title_and_meta_fail() -> None:
    result = precheck("x" * 61, _recipe(["oats"]), "y" * 160)
    assert any("title" in f for f in result.failures)
    assert any("meta" in f for f in result.failures)


def test_revision_changes_when_content_changes() -> None:
    assert revision("t", "a", "m") != revision("t", "b", "m")
    assert revision("t", "a", "m") == precheck("t", "a", "m").revision


def test_wrong_nalla_facts_and_dead_amazon_line_fail() -> None:
    extra = "<p>Nalla, our Beagle in Tel Aviv.</p><p>As an Amazon Associate, I earn.</p>"
    failures = precheck("Treats", _recipe(["oats"], extra), META).failures
    assert any("Beagle" in f for f in failures)
    assert any("city" in f for f in failures)
    assert any("Amazon" in f for f in failures)


def test_ai_tell_words_are_warned() -> None:
    result = precheck("Treats", _recipe(["oats"], "<p>Let's delve into a robust plan.</p>"), META)
    assert result.passed
    assert any("delve" in w and "robust" in w for w in result.warnings)
