# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.orm.model_classes import _init_model_class_attributes, add_to_registry
from odoo.orm.models import MetaModel


def load_fake_owner_models(cls):
    """Make res.partner and res.country attribute set owners for the test class."""
    from .models import ResCountry, ResPartner

    # keep the test extensions out of any later registry load
    for model_def in (ResPartner, ResCountry):
        module_models = MetaModel._module_to_models__[model_def._module]
        if model_def in module_models:
            module_models.remove(model_def)

    registry = cls.registry
    mixin = registry["attribute.set.owner.mixin"]
    names = [ResPartner._name, ResCountry._name]
    backup = {
        name: (registry[name]._base_classes__, dict(registry[name]._inherit_module))
        for name in names
    }

    def restore():
        for name, (bases, inherit_module) in backup.items():
            model_cls = registry[name]
            model_cls._base_classes__ = bases
            model_cls._inherit_module = inherit_module
            mixin._inherit_children.discard(name)
            _init_model_class_attributes(model_cls)
            for model_name in registry.descendants([name], "_inherit", "_inherits"):
                registry[model_name]._setup_done__ = False
        registry._setup_models__(cls.env.cr, names)

    for model_def in (ResPartner, ResCountry):
        add_to_registry(registry, model_def)
    cls.addClassCleanup(restore)
    registry._setup_models__(cls.env.cr, names)
    registry.init_models(cls.env.cr, names, {"models_to_check": True})
