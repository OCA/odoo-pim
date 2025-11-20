import {CharField, charField} from "@web/views/fields/char/char_field";
import {registry} from "@web/core/registry";

// Field type created for each attribute type (see attribute.attribute.create).
const ATTRIBUTE_TYPE_TO_TTYPE = {
    select: "many2one",
    multiselect: "many2many",
    image: "binary",
};

/**
 * Char field for the "widget" of an attribute, suggesting the names of the
 * field widgets that support the attribute's field type.
 */
export class AttributeWidgetNameField extends CharField {
    static template = "attribute_set.AttributeWidgetNameField";

    get datalistId() {
        return `${this.props.id || this.props.name}_suggestions`;
    }

    get fieldType() {
        const {attribute_type, ttype} = this.props.record.data;
        return ATTRIBUTE_TYPE_TO_TTYPE[attribute_type] || attribute_type || ttype;
    }

    get suggestions() {
        const fieldType = this.fieldType;
        return registry
            .category("fields")
            .getEntries()
            .filter(
                ([name, widget]) =>
                    // Skip view-specific variants such as "list.many2many_tags"
                    !name.includes(".") &&
                    (!fieldType || (widget.supportedTypes || []).includes(fieldType))
            )
            .map(([name]) => name)
            .sort();
    }
}

export const attributeWidgetNameField = {
    ...charField,
    component: AttributeWidgetNameField,
};

registry.category("fields").add("attribute_widget_name", attributeWidgetNameField);
