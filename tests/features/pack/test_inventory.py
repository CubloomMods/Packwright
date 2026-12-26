from packwright.features.pack.inventory import write_inventory
from tests.features.pack.test_pack_fixture import PackFixture


class InventoryTests(PackFixture):
    """Class Inventory behaves correctly"""

    def test_write_inventory_lists_each_mod_under_its_category(self) -> None:
        self.lock('alpha core\nbeta qol\n')
        text = write_inventory(self.config).read_text(encoding='utf-8')
        self.assertIn('## core', text)
        self.assertIn('| Beta | beta.jar | 20 | 5 | client |', text)
