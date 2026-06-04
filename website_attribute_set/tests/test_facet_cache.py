# Copyright 2026 ForgeFlow S.L. (https://www.forgeflow.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.tests import TransactionCase

from odoo.addons.website_sale.tests.common import MockRequest

from ..controllers import main as controller_main


class TestFacetCache(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Existing instances
        cls.website = cls.env.ref("website.default_website")

    def setUp(self):
        super().setUp()
        cache_patcher = patch.dict(controller_main.FACET_CACHE, clear=True)
        cache_patcher.start()
        self.addCleanup(cache_patcher.stop)

    def test_cache_store_evicts_oldest_entry(self):
        controller = controller_main.WebsiteSale()
        with (
            patch.object(controller_main, "FACET_CACHE_MAX_ENTRIES", 2),
            MockRequest(self.env, website=self.website),
        ):
            for key in ("first", "second", "third"):
                controller._facet_cache_store(key, [])
            self.assertEqual(list(controller_main.FACET_CACHE), ["second", "third"])
            self.assertIsNone(controller._facet_cache_get("first"))
            self.assertEqual(controller._facet_cache_get("third"), [])
