"""Compatibility shim for Python 3.13 where stdlib 'pipes' was removed.

mrjob 0.7.x imports pipes.quote(); this module provides that API via shlex.quote.
"""

from shlex import quote

__all__ = ["quote"]
