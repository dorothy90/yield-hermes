"""Every fact of the pre-split domain-notes.md survives in the per-turn core or in exactly one yield skill.

Port check for the split only: the fixture is the original text, so an intentional edit of the domain
knowledge fails here. Delete this file and its fixture in the commit that makes the first such edit.
"""
from collections import Counter
from pathlib import Path

from agent.skill_utils import parse_frontmatter

from conftest import PLUGIN_DIR

ORIGINAL = Path(__file__).parent / "fixtures" / "domain-notes.before.md"
CORE = PLUGIN_DIR / "instructions" / "domain-notes.md"

# "above"/"below" pointed at text that now lives in another file.
REWORDED = {
    "아래 cummap 구현의 좌표별 분모와": "cummap 구현(yield:prb-yield-data 스킬)의 좌표별 분모와",
    "위 미확인 사항을 해소한 것으로": "매 턴 지침의 “아직 확인되지 않은 사항”을 해소한 것으로",
}
NEW_PREFIXES = (
    "아래 스킬은 이 문서의 나머지 부분이며",
    "- yield:prb-yield-data — ",
    "- yield:wads-reports — ",
    "- yield:lot-history-legend — ",
)
SKILL_LEAD = "매 턴 지침(용어집, 미확인 사항)과 함께 적용한다."


def units(text):
    """(headings, bullets and paragraphs); an indented or unbroken line continues the unit before it."""
    headings, facts, open_unit = [], [], False
    for line in text.splitlines():
        if not line.strip():
            open_unit = False
        elif line.startswith("#"):
            headings.append(line)
            open_unit = False
        elif line.startswith("- ") or not open_unit:
            facts.append(line)
            open_unit = True
        else:
            facts[-1] += " " + line
    return [" ".join(h.split()) for h in headings], [" ".join(f.split()) for f in facts]


def test_every_original_fact_is_in_exactly_one_destination():
    original = ORIGINAL.read_text(encoding="utf-8")
    for old, new in REWORDED.items():
        assert original.count(old) == 1
        original = original.replace(old, new)
    old_headings, old_facts = units(original)
    assert len(old_facts) == len(set(old_facts)) > 40

    skills = sorted((PLUGIN_DIR / "skills").glob("*/SKILL.md"))
    bodies = [parse_frontmatter(path.read_text(encoding="utf-8"))[1] for path in skills]
    parts = [units(text) for text in [CORE.read_text(encoding="utf-8"), *bodies]]
    headings = {heading for part_headings, _ in parts for heading in part_headings}
    facts = Counter(fact for _, part_facts in parts for fact in part_facts)

    assert {fact: facts[fact] for fact in old_facts if facts[fact] != 1} == {}
    assert set(old_headings) - headings == set()
    added = facts - Counter(old_facts)
    assert added.pop(SKILL_LEAD) == len(skills)
    assert len(added) == len(NEW_PREFIXES) and all(fact.startswith(NEW_PREFIXES) for fact in added)
