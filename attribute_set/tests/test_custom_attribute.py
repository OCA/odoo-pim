# Copyright 2011 Akretion (http://www.akretion.com).
# @author Benoît GUILLOT <benoit.guillot@akretion.com>
# @author Raphaël VALYI <raphael.valyi@akretion.com>
# Copyright 2015 Savoir-faire Linux
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest import mock

from odoo.exceptions import AccessError, UserError
from odoo.tests import common


class TestAttributeSet(common.TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.model_id = cls.env.ref("base.model_res_partner").id
        cls.group = cls.env["attribute.group"].create(
            {"name": "My Group", "model_id": cls.model_id}
        )
        # Do not commit
        cls.env.cr.commit = mock.Mock()

    def _create_attribute(self, vals):
        vals.update(
            {
                "nature": "custom",
                "model_id": self.model_id,
                "field_description": "Attribute {key}".format(
                    key=vals["attribute_type"]
                ),
                "name": "x_{key}".format(key=vals["attribute_type"]),
                "attribute_group_id": self.group.id,
            }
        )
        return self.env["attribute.attribute"].create(vals)

    def test_create_attribute_char(self):
        attribute = self._create_attribute({"attribute_type": "char"})
        self.assertEqual(attribute.ttype, "char")

    def test_create_attribute_selection(self):
        attribute = self._create_attribute(
            {
                "attribute_type": "select",
                "option_ids": [
                    (0, 0, {"name": "Value 1"}),
                    (0, 0, {"name": "Value 2"}),
                ],
            }
        )

        self.assertEqual(attribute.ttype, "many2one")
        self.assertEqual(attribute.relation, "attribute.option")

    def test_create_attribute_multiselect(self):
        attribute = self._create_attribute(
            {
                "attribute_type": "multiselect",
                "option_ids": [
                    (0, 0, {"name": "Value 1"}),
                    (0, 0, {"name": "Value 2"}),
                ],
            }
        )

        self.assertEqual(attribute.ttype, "many2many")
        self.assertEqual(attribute.relation, "attribute.option")

    def _create_relation_attribute(self, model="res.partner"):
        return self._create_attribute(
            {
                "attribute_type": "select",
                "relation_model_id": self.env["ir.model"]._get(model).id,
            }
        )

    def test_button_add_options_returns_client_action(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        attribute.add_relation_options([partner.id])
        action = attribute.button_add_options()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "attribute_set.open_attribute_options")
        params = action["params"]
        self.assertEqual(params["attribute_id"], attribute.id)
        self.assertEqual(params["res_model"], "res.partner")
        self.assertEqual(params["excluded_ids"], [partner.id])

    def test_button_add_options_without_relation_model(self):
        attribute = self._create_attribute({"attribute_type": "select"})
        with self.assertRaises(UserError):
            attribute.button_add_options()

    def test_button_add_options_removes_stale_options(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        other = self.env["res.partner"].create({"name": "Jane Doe"})
        attribute.add_relation_options([partner.id, other.id])
        stale_option = attribute.option_ids.filtered(lambda o: o.value_ref == partner)
        partner.unlink()
        action = attribute.button_add_options()
        self.assertFalse(stale_option.exists())
        self.assertEqual(len(attribute.option_ids), 1)
        self.assertEqual(action["params"]["excluded_ids"], [other.id])

    def test_add_relation_options_other_model(self):
        attribute = self._create_relation_attribute(model="res.country")
        countries = self.env.ref("base.be") | self.env.ref("base.fr")
        attribute.add_relation_options(countries.ids)
        self.assertEqual(
            {option.value_ref for option in attribute.option_ids}, set(countries)
        )
        self.assertEqual(
            set(attribute.option_ids.mapped("name")), set(countries.mapped("name"))
        )

    def test_add_relation_options_single(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        option_ids = attribute.add_relation_options([partner.id])
        self.assertEqual(attribute.option_ids.ids, option_ids)
        self.assertEqual(attribute.option_ids.name, partner.display_name)
        self.assertEqual(attribute.option_ids.value_ref, partner)

    def test_add_relation_options_multiple(self):
        attribute = self._create_relation_attribute()
        partners = self.env["res.partner"].create(
            [{"name": "John Doe"}, {"name": "Jane Doe"}]
        )
        attribute.add_relation_options(partners.ids)
        self.assertEqual(len(attribute.option_ids), 2)
        self.assertEqual(
            {option.value_ref for option in attribute.option_ids}, set(partners)
        )

    def test_add_relation_options_no_duplicate_option(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        other = self.env["res.partner"].create({"name": "Jane Doe"})
        attribute.add_relation_options([partner.id])
        option_ids = attribute.add_relation_options([partner.id, other.id])
        self.assertEqual(len(option_ids), 1)
        self.assertEqual(len(attribute.option_ids), 2)
        self.assertEqual(attribute.add_relation_options([partner.id]), [])
        self.assertEqual(len(attribute.option_ids), 2)

    def test_add_relation_options_duplicate_input_ids(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        attribute.add_relation_options([partner.id, partner.id])
        self.assertEqual(len(attribute.option_ids), 1)

    def test_add_relation_options_nonexistent_record(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        missing_id = partner.id + 100000
        with self.assertRaises(UserError):
            attribute.add_relation_options([partner.id, missing_id])
        # Nothing is created when part of the selection is invalid
        self.assertFalse(attribute.option_ids)

    def test_add_relation_options_invalid_ids(self):
        attribute = self._create_relation_attribute()
        for invalid in ("1", [True], ["1"], [1.5], [None]):
            with self.assertRaises(UserError):
                attribute.add_relation_options(invalid)

    def test_add_relation_options_no_relation_model(self):
        attribute = self._create_attribute({"attribute_type": "select"})
        partner = self.env["res.partner"].create({"name": "John Doe"})
        with self.assertRaises(UserError):
            attribute.add_relation_options([partner.id])

    def test_add_relation_options_requires_single_attribute(self):
        attributes = self._create_relation_attribute() | self._create_attribute(
            {"attribute_type": "multiselect"}
        )
        with self.assertRaises(ValueError):
            attributes.add_relation_options([])

    def test_add_relation_options_access_rights(self):
        attribute = self._create_relation_attribute()
        partner = self.env["res.partner"].create({"name": "John Doe"})
        user = self.env["res.users"].create(
            {
                "name": "Basic User",
                "login": "attribute_basic_user",
                "group_ids": [(6, 0, [self.env.ref("base.group_user").id])],
            }
        )
        # An internal user cannot create attribute options
        with self.assertRaises(AccessError):
            attribute.with_user(user).add_relation_options([partner.id])
        self.assertFalse(attribute.option_ids)

    def test_add_relation_options_record_rule(self):
        attribute = self._create_relation_attribute()
        allowed, forbidden = self.env["res.partner"].create(
            [{"name": "Allowed"}, {"name": "Forbidden"}]
        )
        manager = self.env["res.users"].create(
            {
                "name": "Attribute Manager",
                "login": "attribute_manager",
                "group_ids": [(6, 0, [self.env.ref("base.group_erp_manager").id])],
            }
        )
        self.env["ir.rule"].create(
            {
                "name": "Hide one partner",
                "model_id": self.model_id,
                "domain_force": f"[('id', '!=', {forbidden.id})]",
                "groups": [(6, 0, [self.env.ref("base.group_user").id])],
                "perm_read": True,
                "perm_write": False,
                "perm_create": False,
                "perm_unlink": False,
            }
        )
        attribute_as_manager = attribute.with_user(manager)
        with self.assertRaises(AccessError):
            attribute_as_manager.add_relation_options([allowed.id, forbidden.id])
        self.assertFalse(attribute.option_ids)
        attribute_as_manager.add_relation_options([allowed.id])
        self.assertEqual(attribute.option_ids.value_ref, allowed)

    def test_copy_custom_attribute(self):
        attribute = self._create_attribute({"attribute_type": "char"})
        copy_1 = attribute.copy()
        copy_2 = attribute.copy()
        self.assertEqual(copy_1.name, "x_char_copy1")
        self.assertEqual(copy_2.name, "x_char_copy2")
        self.assertEqual(copy_2.field_description, "Attribute char (copy 2)")
        self.assertNotEqual(copy_1.field_id, attribute.field_id)

    def test_copy_multiple_custom_attributes(self):
        attributes = self._create_attribute(
            {"attribute_type": "char"}
        ) | self._create_attribute({"attribute_type": "integer"})
        copies = attributes.copy()
        self.assertEqual(copies.mapped("name"), ["x_char_copy1", "x_integer_copy1"])

    def test_write_native_attribute_keeps_base_field(self):
        base_field = self.env.ref("base.field_res_partner__website")
        base_description = base_field.field_description
        native = self.env["attribute.attribute"].create(
            {
                "nature": "native",
                "field_id": base_field.id,
                "attribute_group_id": self.group.id,
            }
        )
        custom = self._create_attribute({"attribute_type": "char"})
        # Writing base field properties on a native attribute would raise
        # "Properties of base fields cannot be altered in this manner!"
        (native | custom).write(
            {"field_description": "Renamed", "readonly": True, "sequence": 42}
        )
        self.assertEqual(base_field.field_description, base_description)
        self.assertFalse(base_field.readonly)
        self.assertEqual(native.sequence, 42)
        # The custom attribute is updated as usual
        self.assertEqual(custom.field_description, "Renamed")
        self.assertTrue(custom.readonly)
        self.assertEqual(custom.sequence, 42)
