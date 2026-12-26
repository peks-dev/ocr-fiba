"""
Built-in validation plugins.

Importing this module registers all built-in plugins in the global registry.
This should be imported once at application startup.
"""
from ..registry import register

# Core — extraction consistency (always relevant)
from .core import (
    AppliedCorrectionsPlugin,
    DuplicateNumbersPlugin,
    EntryAndFoulsConsistencyPlugin,
    GhostPlayersPlugin,
    IllegibleMarksPlugin,
    PlayerVsProgressivePlugin,
    PreprocessFallbackPlugin,
    ProgressiveSequencePlugin,
    ProgressiveVsFinalPlugin,
    QuarterSumsPlugin,
)

register(QuarterSumsPlugin())
register(DuplicateNumbersPlugin())
register(GhostPlayersPlugin())
register(ProgressiveVsFinalPlugin())
register(PlayerVsProgressivePlugin())
register(ProgressiveSequencePlugin())
register(EntryAndFoulsConsistencyPlugin())
register(IllegibleMarksPlugin())
register(PreprocessFallbackPlugin())
register(AppliedCorrectionsPlugin())

# FIBA sport rules
from .fiba_rules import PlayerFoulsPlugin, TeamFoulsPlugin  # noqa: E402  (grouped with its registration)

register(PlayerFoulsPlugin())
register(TeamFoulsPlugin())

# Referee use case
from .referee import PlayerPointsSumPlugin, WinnerConsistencyPlugin  # noqa: E402  (grouped with its registration)

register(PlayerPointsSumPlugin())
register(WinnerConsistencyPlugin())
