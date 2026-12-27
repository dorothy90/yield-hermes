"""One test, two stored process names.

The plant stores a test's process name (PROCESS, OPER_DET_DESC, PROC_GBN_CD, OPER_DESC) as 'PT1H' in some
tables or rows and 'PT1H TEST' in others. Filters bind both spellings with ``COL IN (...)`` so the column
stays bare for indexes and partitions; everything read out is the canonical 'PT1H TEST', the name the
reports and their results already use. The bin category PARAM_NM is always the bare 'PT1H'.
"""
from typing import Annotated

from pydantic import AfterValidator

TESTS = ('PT1H', 'PT1C', 'PT2H')  # plant test order
PROCESS_COLUMNS = frozenset({'PROCESS', 'OPER_DET_DESC', 'PROC_GBN_CD', 'OPER_DESC'})


def _test(name):
    words = name.upper().split()
    return words[0] if words[:1] and words[0] in TESTS and words[1:] in ([], ['TEST']) else None


def canonical_process(name: str) -> str:
    """'PT1H' or 'PT1H TEST' → 'PT1H TEST'; any other name is returned as written."""
    test = _test(name)
    return f'{test} TEST' if test else name


def process_spellings(name: str) -> tuple[str, ...]:
    """Every stored spelling of the test: ('PT1H', 'PT1H TEST'); any other name alone."""
    test = _test(name)
    return (test, f'{test} TEST') if test else (name,)


def spelling_binds(prefix: str, names) -> dict[str, str]:
    """Binds for ``COL IN (...)`` over every spelling of `names`."""
    spellings = dict.fromkeys(spelling for name in names for spelling in process_spellings(name))
    return {f'{prefix}{i}': spelling for i, spelling in enumerate(spellings)}


def bind_slots(binds) -> str:
    return ', '.join(f':{name}' for name in binds)


def canonical_process_sql(column: str) -> str:
    """SQL for the canonical name of `column`. For SELECT, PARTITION BY and small-table joins, never a filter."""
    return f"CASE WHEN {column} IN ({', '.join(map(repr, TESTS))}) THEN {column}||' TEST' ELSE {column} END"


# A tool argument naming a test: either spelling is accepted and it is the canonical name from there on.
ProcessName = Annotated[str, AfterValidator(canonical_process)]
