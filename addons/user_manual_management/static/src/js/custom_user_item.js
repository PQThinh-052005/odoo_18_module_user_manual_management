/** @odoo-module **/

import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";

const userMenuRegistry = registry.category("user_menuitems");

userMenuRegistry.add("action_user_manual_manual_user", (env) => ({
    type: "item",
    id: "action_user_manual_manual_user",
    description: _t("Tài liệu hướng dẫn"),
    callback: () => {
        // Thay vì chỉ gọi tên action, chúng ta định nghĩa action một cách tường minh
        env.services.action.doAction({
            type: 'ir.actions.act_window',
            name: _t('Tài Liệu Hướng Dẫn'),
            res_model: 'user_manual.manual',
            // Dòng này là quan trọng nhất:
            // Nó chỉ định rõ các view sẽ được sử dụng trong popup.
            views: [[false, 'kanban']],
            target: 'new', // Mở trong popup
        });
    },
    sequence: 100,
}));