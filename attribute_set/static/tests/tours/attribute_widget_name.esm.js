import {registry} from "@web/core/registry";

function checkSuggestions(expected, unexpected) {
    // The trigger waits until the suggestions are refreshed for the new type
    return {
        content: `Suggestions include ${expected} but not ${unexpected}`,
        trigger:
            ".o_field_attribute_widget_name" +
            `:has(datalist option[value='${expected}'])` +
            `:not(:has(datalist option[value='${unexpected}']))`,
    };
}

registry.category("web_tour.tours").add("attribute_set_widget_name", {
    steps: () => [
        {
            content: "The widget input is linked to the suggestions",
            trigger: ".o_field_attribute_widget_name input[list]",
        },
        {
            content: "Open the attribute type menu",
            trigger: ".o_field_widget[name='attribute_type'] input",
            run: "click",
        },
        {
            content: "Select the Multiselect attribute type",
            trigger: ".o_select_menu_item:contains(Multiselect)",
            run: "click",
        },
        checkSuggestions("many2many_tags", "boolean_toggle"),
        {
            content: "Open the attribute type menu",
            trigger: ".o_field_widget[name='attribute_type'] input",
            run: "click",
        },
        {
            content: "Select the Boolean attribute type",
            trigger: ".o_select_menu_item:contains(Boolean)",
            run: "click",
        },
        checkSuggestions("boolean_toggle", "many2many_tags"),
        {
            content: "Discard the new attribute",
            trigger: ".o_form_button_cancel",
            run: "click",
        },
        {
            content: "Back on the attribute list",
            trigger: ".o_list_view",
        },
    ],
});
