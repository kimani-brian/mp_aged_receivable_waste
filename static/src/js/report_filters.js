/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ReportFilters } from "@account_reports_community/js/components/report_filters";

patch(ReportFilters.prototype, {
    get showWasteManagement() {
        return "waste_management" in this.options;
    },

    get wasteManagementChecked() {
        return Boolean(this.options.waste_management);
    },

    toggleWasteManagement(ev) {
        this.props.onApply({ waste_management: ev.target.checked });
    },
});
