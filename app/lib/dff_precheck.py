"""Script-first quality gate for DogFoodAndFun drafts (the `dff-auditor` draft gate).

Pure and I/O-free. Runs the hard, deterministic rules BEFORE any model reads a
draft, so a canine toxin or a banned credential claim can never be waved
through by a model that "felt" the draft was fine. The auditor agent reads
only what this module flags.

Rules come from `post_instructions.md` (brand voice), the 2026-11-17 audit
(`ACTION-PLAN.md`: scraped recipes, invented test claims, float amounts,
truncated metas) and the existing safety scanners, which are reused, not
copied:

- `recipe_db.safety` -- canine-toxic ingredients (hard) and salt/fat (soft).
- `lib.medical_claims_validator` -- vet/nutritionist/cure/dosage claims.

Toxic terms are scanned ONLY in ingredient lines (list items under an
"Ingredients" heading), never in prose: a post that says "never add garlic"
must not fail. Biased toward false positives everywhere else, because a human
(Gil) approves every draft in Notion before it goes live.

`revision()` is the hash the auditor writes to Notion as "Verified revision".
The chief applies an approved change only when the live draft still hashes to
that value, so an edit made after review sends the draft back through here.
"""

from __future__ import annotations

import hashlib
import html
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from lib.medical_claims_validator import find_banned_claims

_RECIPE_PUBLISHER = Path(__file__).resolve().parent.parent / "recipe-publisher"
if str(_RECIPE_PUBLISHER) not in sys.path:
    sys.path.insert(0, str(_RECIPE_PUBLISHER))

from recipe_db.safety import scan_ingredient_lines, soft_warning_lines

TITLE_MAX = 60
META_MAX = 155
META_MIN = 70

# Phrases post_instructions.md forbids outright (lowercase, word-bounded).
_BANNED_PHRASES: dict[str, str] = {
    "ultimate guide": "'Ultimate Guide' is banned in titles and copy",
    "vet's perspective": "no 'Vet's Perspective' framing",
    "vet-approved": "no 'vet-approved' framing",
    "vet approved": "no 'vet approved' framing",
    "nutritionist approved": "no 'Nutritionist Approved' framing",
    "expert advice": "no 'Expert Advice' framing",
    "moment of reflection": "no religious 'Moment of Reflection' sections",
    "as a pet professional": "the author is not a pet professional",
}
# Canonical facts (brands/dogfoodandfun/data/config/nalla_facts.md): Nalla is a
# ~50 lb shepherd mix, no city is named, and the Amazon account closed 2026-10-10.
_FACT_ERRORS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bbeagle\b", re.I), "Nalla is a shepherd mix, never a Beagle"),
    (re.compile(r"\btel aviv\b|\bisrael\b", re.I), "no city or country is named"),
    (re.compile(r"as an amazon associate", re.I), "Amazon Associates line (account closed)"),
    (re.compile(r"tag=dogfood(and)?fun01-20", re.I), "dead Amazon affiliate tag"),
)
# AI-tell words banned by brand_longform_voice_guide.md: warned, not failed.
_AI_TELL_RE = re.compile(
    r"\b(delve|tapestry|testament|beacon|pivotal|paramount|myriad|plethora|robust|"
    r"seamless|holistic|realm|underscore|game-changer|deep dive|treasure trove|"
    r"multifaceted|meticulous|embark|invaluable|unwavering|ever-evolving|furthermore|"
    r"moreover|in conclusion|it'?s worth noting)\b",
    re.I,
)
_BIBLE_RE = re.compile(r"\b(proverbs|psalms?|scripture|bible verse)\b", re.IGNORECASE)
_AI_ALT_RE = re.compile(
    r"alt\s*=\s*\"[^\"]*(chatgpt|gemini|dall-?e|midjourney|ai[- ]generated)[^\"]*\"",
    re.IGNORECASE,
)

# Claims the audit found invented. Not banned outright (a real, sourced test is
# fine) -- flagged so the auditor demands a source or a rewrite.
_UNVERIFIED_CLAIM_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bcontrolled (trial|experiment|study)\b", re.I), "controlled trial claim"),
    (re.compile(r"\bcrossover (trial|study)\b", re.I), "crossover trial claim"),
    (re.compile(r"\bpeer[- ]reviewed\b", re.I), "peer-reviewed claim"),
    (re.compile(r"\b\d+\+? years of data\b", re.I), "years-of-data claim"),
    (
        re.compile(r"\b\d{1,3}(\.\d+)?% (increase|decrease|reduction|drop|rise)\b", re.I),
        "percentage effect claim",
    ),
    (
        re.compile(r"\b(we|i) (tested|stress-tested|trialled|trialed) \d+\b", re.I),
        "counted first-hand test claim",
    ),
    (
        re.compile(r"\b\d+[- ](week|month)s? (test|trial|experiment)\b", re.I),
        "timed first-hand test claim",
    ),
)
_FLOAT_AMOUNT_RE = re.compile(r"\b\d+\.\d{4,}\b")  # scraper artifact: 0.33333334326744 cup
_DISCLOSURE_RE = re.compile(r"affiliate disclosure|affiliate links?", re.I)
_EXTERNAL_LINK_RE = re.compile(r"href\s*=\s*\"https?://(?!(www\.)?dogfoodandfun\.com)", re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_INGREDIENT_HEADING_RE = re.compile(r"<h[1-6][^>]*>[^<]*ingredient[^<]*</h[1-6]>", re.I)
_NEXT_HEADING_RE = re.compile(r"<h[1-6][^>]*>", re.I)
_LI_RE = re.compile(r"<li[^>]*>(.*?)</li>", re.I | re.S)


@dataclass
class PrecheckResult:
    """Outcome of one draft check. `failures` block; `warnings` go to the model."""

    revision: str
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failures

    def as_dict(self) -> dict[str, object]:
        return {
            "status": "pass" if self.passed else "fail",
            "revision": self.revision,
            "failures": self.failures,
            "warnings": self.warnings,
        }


def revision(title: str, content: str, meta: str = "") -> str:
    """Stable short hash of what Gil approves: title, body and meta description."""
    digest = hashlib.sha256(f"{title}\x1f{content}\x1f{meta}".encode()).hexdigest()
    return digest[:16]


def plain_text(content_html: str) -> str:
    """Strip tags and unescape entities, keeping line breaks between blocks."""
    text = re.sub(r"</(p|li|h[1-6]|div|tr)>", "\n", content_html, flags=re.I)
    return html.unescape(_TAG_RE.sub(" ", text))


def ingredient_lines(content_html: str) -> list[str]:
    """List items that sit under an 'Ingredients' heading, up to the next heading."""
    lines: list[str] = []
    for heading in _INGREDIENT_HEADING_RE.finditer(content_html):
        rest = content_html[heading.end() :]
        nxt = _NEXT_HEADING_RE.search(rest)
        section = rest[: nxt.start()] if nxt else rest
        lines.extend(plain_text(m.group(1)).strip() for m in _LI_RE.finditer(section))
    return [line for line in lines if line]


def _check_title(title: str, result: PrecheckResult) -> None:
    if not title.strip():
        result.failures.append("title is empty")
    elif len(title) > TITLE_MAX:
        result.failures.append(f"title is {len(title)} chars (max {TITLE_MAX})")


def _check_meta(meta: str, result: PrecheckResult) -> None:
    meta = meta.strip()
    if not meta:
        result.warnings.append("no meta description")
        return
    if len(meta) > META_MAX:
        result.failures.append(f"meta description is {len(meta)} chars (max {META_MAX})")
    elif len(meta) < META_MIN:
        result.warnings.append(f"meta description is short ({len(meta)} chars)")
    if meta.endswith(("…", "...", "[…]")) or (meta[-1].isalnum() and len(meta) > 120):
        result.warnings.append("meta description looks cut off mid-sentence")


def _check_recipe_safety(content: str, result: PrecheckResult) -> None:
    lines = ingredient_lines(content)
    if not lines:
        return
    toxic, safe = scan_ingredient_lines(lines)
    if not safe:
        result.failures.append(f"canine-toxic ingredient(s): {', '.join(toxic)}")
    soft = soft_warning_lines(lines)
    if soft:
        result.warnings.append(f"check amounts for: {', '.join(soft)}")


def _check_voice(title: str, content: str, result: PrecheckResult) -> None:
    text = f"{title}\n{plain_text(content)}"
    lowered = text.lower()
    for phrase, reason in _BANNED_PHRASES.items():
        if re.search(rf"(?<![a-z]){re.escape(phrase)}(?![a-z])", lowered):
            result.failures.append(reason)
    if _BIBLE_RE.search(text):
        result.failures.append("religious reference (no Bible quotes)")
    claims = find_banned_claims(text)
    if claims:
        result.failures.append(f"medical or credential claim(s): {', '.join(claims)}")
    if _AI_ALT_RE.search(content):
        result.failures.append("AI-tool name in image alt text")
    for pattern, label in _UNVERIFIED_CLAIM_RES:
        match = pattern.search(text)
        if match:
            result.warnings.append(f"{label} needs a source or a rewrite: '{match.group(0)}'")
    for pattern, reason in _FACT_ERRORS:
        if pattern.search(text) or pattern.search(content):
            result.failures.append(reason)
    tells = sorted({m.group(0).lower() for m in _AI_TELL_RE.finditer(text)})
    if tells:
        result.warnings.append(f"AI-tell words from the voice guide: {', '.join(tells)}")
    if _FLOAT_AMOUNT_RE.search(text):
        result.failures.append("scraper float amount (e.g. 0.33333334326744)")


def precheck(title: str, content_html: str, meta: str = "") -> PrecheckResult:
    """Run every hard rule over one draft. Pure; safe to call in tests."""
    result = PrecheckResult(revision=revision(title, content_html, meta))
    _check_title(title, result)
    _check_meta(meta, result)
    _check_recipe_safety(content_html, result)
    _check_voice(title, content_html, result)
    if not _DISCLOSURE_RE.search(content_html):
        result.failures.append("affiliate disclosure block is missing")
    if not _EXTERNAL_LINK_RE.search(content_html):
        result.warnings.append("no outbound source link")
    return result
