/** @odoo-module **/
import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SuproDashboard extends Component {
    static template = "supro_dashboard.Dashboard";
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.actionService = useService("action");
        this.periods = [
            ["mois", "Ce mois"],
            ["trimestre", "Ce trimestre"],
            ["annee", "Année scolaire"],
            ["tout", "Tout"],
        ];
        this.state = useState({ period: "annee", data: null, loading: true, showDefs: false });
        onWillStart(() => this.load());
    }

    async load() {
        this.state.loading = true;
        this.state.data = await this.orm.call("supro.dashboard", "get_data", [this.state.period]);
        this.state.loading = false;
    }

    async setPeriod(period) {
        this.state.period = period;
        await this.load();
    }

    toggleDefs() {
        this.state.showDefs = !this.state.showDefs;
    }

    open(action) {
        if (action) {
            this.actionService.doAction(action);
        }
    }

    money(value) {
        if (value === null || value === undefined) {
            return "—";
        }
        return Math.round(value).toLocaleString("fr-FR") + " DH";
    }

    number(value) {
        if (value === null || value === undefined) {
            return "—";
        }
        return Number(value).toLocaleString("fr-FR");
    }

    display(value, type) {
        return type === "money" ? this.money(value) : this.number(value);
    }

    width(value, max) {
        if (!max || !value) {
            return "width: 0%";
        }
        return "width: " + Math.max(3, Math.round((100 * value) / max)) + "%";
    }
}

registry.category("actions").add("supro_dashboard", SuproDashboard);
