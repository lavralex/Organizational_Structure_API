from typing import Annotated

from pydantic import BeforeValidator, StringConstraints


def _strip(value: str) -> str:
    return value.strip()


TrimmedStr200 = Annotated[
    str,
    BeforeValidator(_strip),
    StringConstraints(min_length=1, max_length=200),
]
