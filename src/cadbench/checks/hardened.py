"""Hardened contract: one function per check type in schemas.Check."""

from __future__ import annotations

from build123d import Shape

from ..schemas import HardenedContract, Report


def evaluate(contract: HardenedContract, bodies: dict[str, Shape]) -> Report:
    raise NotImplementedError
