from packwright.integrations.mushoku_tensei.drops import (
    DRAGON_BONE,
    GREATER,
    HIGH,
    LESSER,
)
from packwright.shared.emc_values import EmcValues

EMC = EmcValues(
    {
        LESSER: 100_000,
        GREATER: 400_000,
        HIGH: 1_500_000,
        DRAGON_BONE: 800_000,
        'mushoku_tensei:dragon_scale_red': 1_500_000,
        'mushoku_tensei:dragon_scale_wyvern': 1_500_000,
    }
)
