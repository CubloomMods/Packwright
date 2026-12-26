from dataclasses import dataclass


@dataclass(frozen=True)
class NativeRank:
    """How much practice and study Mineshoku itself requires for one spell rank."""

    name: str  # rank as Mineshoku calls it, from elementary to god
    proficiency: int  # school proficiency needed to cast a spell of this rank
    learn_knowledge: int  # school Knowledge needed to learn a spell of this rank
    tab_knowledge: int  # best-school Knowledge needed to open this rank's Magic tab

    @property
    def knowledge(self) -> int:
        """The Knowledge the Library asks for: enough to learn the spell and to see it in the Magic screen."""
        return max(self.learn_knowledge, self.tab_knowledge)
