{
    "name": "Attribute Set",
    "version": "19.0.1.1.7",
    "category": "Generic Modules/Others",
    "license": "AGPL-3",
    "author": "Akretion,Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/odoo-pim",
    "depends": ["web", "base_sparse_field"],
    "data": [
        "security/ir.model.access.csv",
        "security/attribute_security.xml",
        "views/menu_view.xml",
        "views/attribute_attribute_view.xml",
        "views/attribute_group_view.xml",
        "views/attribute_option_view.xml",
        "views/attribute_set_view.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "attribute_set/static/src/js/attribute_option_dialog.esm.js",
        ],
    },
    "external_dependencies": {"python": ["unidecode"]},
    "installable": True,
}
