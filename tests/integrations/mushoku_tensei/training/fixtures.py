from packwright.integrations.mushoku_tensei.training_prices import TrainingPrices
from packwright.shared.emc_values import EmcValues
from tests.integrations.mushoku_tensei.training.chapter import Chapter


def prices(**extra: object) -> object:
    """Sigil prices for a made-up wolf whose loot is worth a known amount."""
    loot = {'m:wolf': [{'rolls': 1, 'entries': [{'item': 'a:x', 'weight': 1, 'min': 2, 'max': 2}]}]}
    return TrainingPrices(
        [Chapter()], 5, 0.5, 1.0, loot, EmcValues({'a:x': 100}), code_drops=lambda *a: 0, namespace='m:', **extra
    )
