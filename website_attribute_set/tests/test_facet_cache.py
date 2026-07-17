# Copyright 2026 ForgeFlow S.L. (https://www.forgeflow.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.tests import TransactionCase

from odoo.addons.website_sale.tests.common import MockRequest

from ..controllers import main as controller_main
from ..models.mixins import FACET_CACHE_VERSION_PARAM


class TestFacetCache(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        # Models
        cls.IrConfigParameter = cls.env["ir.config_parameter"]
        # Existing instances
        cls.product_model = cls.env.ref("product.model_product_template")
        cls.website = cls.env.ref("website.default_website")
        # Instances
        cls.attr_group = cls.env["attribute.group"].create(
            {"name": "Facet Cache Group", "model_id": cls.product_model.id}
        )
        cls.attr_set = cls.env["attribute.set"].create(
            {"name": "Facet Cache Set", "model_id": cls.product_model.id}
        )
        cls.other_set = cls.env["attribute.set"].create(
            {"name": "Facet Cache Other Set", "model_id": cls.product_model.id}
        )
        cls.attribute = cls.env["attribute.attribute"].create(
            {
                "nature": "custom",
                "field_description": "Facet Cache Color",
                "name": "x_facet_cache_color",
                "attribute_type": "char",
                "attribute_group_id": cls.attr_group.id,
                "attribute_set_ids": [(4, cls.attr_set.id)],
                "model_id": cls.product_model.id,
                "e_com_visibility": True,
                "e_com_filter": True,
            }
        )
        cls.product = cls.env["product.template"].create(
            {"name": "Facet Cache Product", "attribute_set_id": cls.attr_set.id}
        )

    def setUp(self):
        super().setUp()
        self.env.cr.flush()
        cache_patcher = patch.dict(controller_main.FACET_CACHE, clear=True)
        cache_patcher.start()
        self.addCleanup(cache_patcher.stop)

    def _get_version(self):
        return self.IrConfigParameter.sudo().get_param(FACET_CACHE_VERSION_PARAM)

    def _count_set_param(self):
        IrConfigParameter = self.env.registry["ir.config_parameter"]
        return patch.object(
            IrConfigParameter,
            "set_param",
            autospec=True,
            side_effect=IrConfigParameter.set_param,
        )

    def test_facet_changes_bump_version_once(self):
        version = self._get_version()
        with self._count_set_param() as set_param:
            self.attribute.e_com_show_count = True
            self.other_set.parent_id = self.attr_set
            self.product.attribute_set_id = self.other_set
            self.env.cr.flush()
        self.assertEqual(set_param.call_count, 1)
        self.assertNotEqual(self._get_version(), version)

    def test_other_changes_keep_version(self):
        version = self._get_version()
        with self._count_set_param() as set_param:
            self.attribute.e_com_digit_grouping = False
            self.attr_set.name = "Facet Cache Set Renamed"
            self.product.attribute_set_id = self.attr_set
            self.product.name = "Facet Cache Product Renamed"
            self.env.cr.flush()
        self.assertEqual(set_param.call_count, 0)
        self.assertEqual(self._get_version(), version)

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
