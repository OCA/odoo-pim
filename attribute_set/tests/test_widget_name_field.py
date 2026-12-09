# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestWidgetNameField(HttpCase):
    def test_widget_name_suggestions(self):
        self.start_tour(
            "/odoo/action-attribute_set.attribute_attribute_form_action/new",
            "attribute_set_widget_name",
            login="admin",
        )
