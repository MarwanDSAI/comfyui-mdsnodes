import { app } from "../../scripts/app.js";
import { ComfyWidgets } from "../../scripts/widgets.js";

app.registerExtension({
    name: "MarNodes.ShowAnySuite",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        const isMultiLine = nodeData.name === "MarShowAny";
        const isOneLine = nodeData.name === "MarShowAnyOneLine";

        if (isMultiLine || isOneLine) {
            function populateText(node, textArray) {
                let debugWidget = node.widgets?.find((w) => w.name === "debug_display");

                if (!debugWidget) {
                    debugWidget = ComfyWidgets["STRING"](
                        node,
                        "debug_display",
                        ["STRING", { multiline: isMultiLine }],
                        app
                    ).widget;

                    // Multiline creates an HTML DOM element (inputEl); single-line uses a LiteGraph canvas widget
                    if (debugWidget.inputEl) {
                        debugWidget.inputEl.readOnly = true;
                        debugWidget.inputEl.style.opacity = 0.9;
                        debugWidget.inputEl.style.fontFamily = "monospace";
                        debugWidget.inputEl.placeholder = "Connected input will display here as text...";
                    } else {
                        // Hide the "debug_display" label while keeping widget.name intact for lookup
                        debugWidget.label = " ";
                        // Prevent manual editing on the single-line LiteGraph canvas widget
                        debugWidget.disabled = true;
                        debugWidget.options = debugWidget.options || {};
                        debugWidget.options.disabled = true;
                    }

                    node.setSize?.(node.computeSize());
                }

                const rawVal = Array.isArray(textArray) ? textArray.join(isOneLine ? " " : "\n") : String(textArray ?? "");
                debugWidget.value = isOneLine ? rawVal.replace(/[\r\n]+/g, " ").trim() : rawVal;

                app.graph?.setDirtyCanvas(true, false);
            }

            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                onNodeCreated?.apply(this, arguments);
                populateText(this, [""]);
            };

            const onExecuted = nodeType.prototype.onExecuted;
            nodeType.prototype.onExecuted = function (message) {
                onExecuted?.apply(this, arguments);
                if (message?.text) {
                    populateText(this, message.text);
                }
            };

            const onConfigure = nodeType.prototype.onConfigure;
            nodeType.prototype.onConfigure = function (info) {
                onConfigure?.apply(this, arguments);
                const values = info?.widgets_values ?? this.widgets_values;
                if (values?.length) {
                    populateText(this, values);
                }
            };
        }
    },
});