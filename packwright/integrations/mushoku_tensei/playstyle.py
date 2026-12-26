from dataclasses import dataclass


@dataclass(frozen=True)
class Playstyle:
    """One way of moving through magic: how many schools are mastered and how much Knowledge is found in treatises instead of bought."""

    name: str  # how the report names this kind of player
    schools: int  # how many schools of magic the player masters
    found_knowledge: int = 0  # Knowledge already in each mastered school from treatises found by exploring
