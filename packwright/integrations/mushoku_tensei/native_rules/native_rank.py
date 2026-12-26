from dataclasses import dataclass


@dataclass(frozen=True)
class NativeRank:
    """What Mineshoku demands for one rank."""

    name: str
    proficiency: int  # school proficiency needed to cast a spell of this rank
    learn_knowledge: int  # school Knowledge needed to learn a spell of this rank
    tab_knowledge: int  # best-school Knowledge needed to open this rank's Magic tab

    @property
    def knowledge(self) -> int:
        """The Knowledge the Library asks for: enough to learn the spell and to see it in the Magic screen."""
        return max(self.learn_knowledge, self.tab_knowledge)
