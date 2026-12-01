import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "MDSNodes.LoraSelectorToggle",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name !== "MarLoraSelector") return;

        nodeType.prototype.updateLoraLockStates = function () {
            if (!this.widgets) return;

            for (const i of [1, 2, 3]) {
                const toggleWidget = this.widgets.find((w) => w.name === `enable_${i}`);
                if (!toggleWidget) continue;

                // Keep controls active if the toggle is driven externally by a wire
                const isConvertedToggle = toggleWidget.type === "converted-widget";
                const isEnabled = isConvertedToggle ? true : Boolean(toggleWidget.value);

                // Lock lora_name, strength, and clip_strength together when OFF
                const slotWidgets = [
                    `lora_name_${i}`,
                    `strength_${i}`,
                    `clip_strength_${i}`,
                ];

                for (const widgetName of slotWidgets) {
                    const widget = this.widgets.find((w) => w.name === widgetName);
                    if (!widget) continue;

                    if (widget.type !== "converted-widget") {
                        widget.disabled = !isEnabled;
                    }
                    if (widget.inputEl) {
                        widget.inputEl.disabled = !isEnabled;
                    }
                }
            }

            this.setDirtyCanvas(true, true);
        };

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            if (onNodeCreated) onNodeCreated.apply(this, arguments);

            if (this.widgets) {
                for (const i of [1, 2, 3]) {
                    const toggleWidget = this.widgets.find((w) => w.name === `enable_${i}`);
                    if (toggleWidget) {
                        const origCallback = toggleWidget.callback;
                        toggleWidget.callback = (...args) => {
                            if (origCallback) origCallback.apply(toggleWidget, args);
                            this.updateLoraLockStates();
                        };
                    }
                }
            }

            this.updateLoraLockStates();
        };

        const onWidgetChanged = nodeType.prototype.onWidgetChanged;
        nodeType.prototype.onWidgetChanged = function (name, value, oldValue, widget) {
            if (onWidgetChanged) onWidgetChanged.apply(this, arguments);
            if (name === "enable_1" || name === "enable_2" || name === "enable_3") {
                this.updateLoraLockStates();
            }
        };

        const onConnectionsChange = nodeType.prototype.onConnectionsChange;
        nodeType.prototype.onConnectionsChange = function () {
            if (onConnectionsChange) onConnectionsChange.apply(this, arguments);
            setTimeout(() => this.updateLoraLockStates(), 0);
        };

        const onConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function (info) {
            if (onConfigure) onConfigure.apply(this, arguments);
            setTimeout(() => this.updateLoraLockStates(), 0);
        };
    },
});