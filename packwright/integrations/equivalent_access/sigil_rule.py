"""A sigil must not let the player skip a kill a later quest asks for."""

from packwright.features.quests import model as M
from packwright.features.quests.model import Reward
from packwright.features.quests.reward_policy.finding import Finding
from packwright.features.quests.reward_policy.reward_context import RewardContext
from packwright.integrations.equivalent_access.rewards import Sigil


class SigilRule:
    """A RewardRule for summoning sigils."""

    def judge(self, reward: Reward, context: RewardContext) -> tuple[list[Finding], list[Finding]]:
        """A sigil for a creature a later quest wants killed is an error; a retry is only a warning."""
        errors: list[Finding] = []
        warnings: list[Finding] = []
        if not isinstance(reward, Sigil):
            return errors, warnings
        where = context.where
        for chapter_key, quest in context.quests:
            for task in quest.tasks:
                if not isinstance(task, M.Kill) or task.entity != reward.entity:
                    continue
                other = '%s/%s' % (chapter_key, quest.key)
                if context.reached_first(chapter_key, quest):
                    text = '%s: the sigil summons %s again, which %s already required' % (where, reward.entity, other)
                    warnings.append(Finding('sigil-retry', where, other, text))
                else:
                    text = '%s: the sigil summons %s, which the later quest %s asks you to kill' % (
                        where,
                        reward.entity,
                        other,
                    )
                    errors.append(Finding('sigil-shortcut', where, other, text))
        return errors, warnings
