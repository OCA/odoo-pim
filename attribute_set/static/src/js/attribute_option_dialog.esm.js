import {SelectCreateDialog} from "@web/views/view_dialogs/select_create_dialog";
import {registry} from "@web/core/registry";

/**
 * Copyright 2026 Kobros-Tech LTD (http://www.kobros-tech.com).
 * @author Mohamed Alkobrosli <mohamed@kobros-tech.com>
 * License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).
 */

/**
 * Client action opened by `attribute.attribute.button_add_options`.
 *
 * It lets the user pick records of the attribute's relational model and asks
 * the server to create the matching `attribute.option` records. The domain
 * only hides the records that already have an option: the server validates
 * the selection again in `add_relation_options`.
 *
 * Registered as a function action: no controller is pushed, so the attribute
 * form stays on screen below the dialog.
 */
async function openAttributeOptions(env, action) {
    const {attribute_id, res_model, excluded_ids, title} = action.params || {};
    const {dialog, orm, action: actionService} = env.services;
    dialog.add(SelectCreateDialog, {
        title,
        resModel: res_model,
        domain: [["id", "not in", excluded_ids || []]],
        multiSelect: true,
        noCreate: true,
        onSelected: async (resIds) => {
            if (!resIds.length) {
                return;
            }
            await orm.call("attribute.attribute", "add_relation_options", [
                [attribute_id],
                resIds,
            ]);
            // Reload the form that is still displayed below the dialog
            await actionService.doAction({
                type: "ir.actions.client",
                tag: "soft_reload",
            });
        },
    });
}

registry
    .category("actions")
    .add("attribute_set.open_attribute_options", openAttributeOptions);
