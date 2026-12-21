"""Naive contract: the original cad-verify spec, kept with its loopholes as the baseline."""

from __future__ import annotations

from build123d import Shape

from ..schemas import NaiveContract, Report


def evaluate(contract: NaiveContract, bodies: dict[str, Shape]) -> Report:
    raise NotImplementedError
