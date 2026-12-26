import unittest

from packwright.features.economy.model import ActiveStage, GeneratorSpec, Haul
from packwright.features.economy.simulate import ActiveIncome, EfficientPlayer


def spec(cost: int, income: int) -> object:
    """A generator with a fixed price, so the timing is easy to work out."""
    return GeneratorSpec('g', 'g', 'minecraft:stone', cost, income, 1.0)


class SimulateTests(unittest.TestCase):
    """Class Simulate behaves correctly"""

    def test_run_buys_when_the_generator_becomes_affordable(self) -> None:
        first = EfficientPlayer([spec(100, 10)], base_income=10).run(horizon_hours=1).snapshots[1]
        self.assertEqual((first.minute, first.income_per_minute), (10.0, 20.0))

    def test_active_income_follows_its_stages(self) -> None:
        income = ActiveIncome((ActiveStage('late', 1, (Haul('a:x', 60, 60),)),), 1.0)
        self.assertEqual((income.per_minute(0), income.per_minute(60)), (0.0, 60.0))

    def test_a_lump_at_the_start_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            ActiveIncome((), 1.0, lumps=[(0, 5)])
