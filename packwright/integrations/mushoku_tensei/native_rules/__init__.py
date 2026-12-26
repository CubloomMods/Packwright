"""What Mineshoku itself decides about magic, read from its code and data. The pack never changes these numbers; it builds on them.

Verified against mushoku_tensei-0.1.0-alpha-m195 (decompiled `Progression`, `SpellTomeItem`, `CastingManager`, `ModCommands`, `Race`, `OriginPerks`):
  - casting a spell needs the school's *proficiency* rank (proficiency thresholds below), and the spell must be known;
  - learning a spell from a tome needs the school's *Knowledge* (`learn_knowledge`, the same for every spell of a rank, both schools of a melded spell);
  - a Magic tab is visible when the player's *best* school reaches `tab_knowledge`. For three ranks that is more than learning needs, so a
    spell bought at the learning threshold could be hidden: the Library asks for the larger of the two in the spell's own school."""

from packwright.integrations.mushoku_tensei.native_rules.fact_ids import FactIds
from packwright.integrations.mushoku_tensei.native_rules.magic_facts import MagicFacts
from packwright.integrations.mushoku_tensei.native_rules.native_rank import NativeRank
from packwright.integrations.mushoku_tensei.native_rules.ranks import NATIVE_RANKS, NORMAL_SCHOOLS, TOUKI_FIELDS

__all__ = ['FactIds', 'MagicFacts', 'NATIVE_RANKS', 'NORMAL_SCHOOLS', 'NativeRank', 'TOUKI_FIELDS']
