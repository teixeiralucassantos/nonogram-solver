"""Nonogram (picross) solver via line constraint propagation, built from scratch."""

from .nonogram import line_possibilities, solve

__version__ = "0.1.0"

__all__ = ["line_possibilities", "solve"]
