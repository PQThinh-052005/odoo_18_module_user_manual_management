/** @odoo-module **/

import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";

const userMenuRegistry = registry.category("user_menuitems");

const ACTION_XML_ID = "user_manual_management_v11.action_user_manual_user"; 

userMenuRegistry.add("action_user_manual_user", (env) => ({
    type: "item",
    id: "action_user_manual_user_js", 
    description: _t("Tài liệu hướng dẫn"),
    callback: () => {
        
        env.services.action.doAction(
            ACTION_XML_ID, 
            { 
                target: 'new', 
            }
        );
    },
    sequence: 1,
}));