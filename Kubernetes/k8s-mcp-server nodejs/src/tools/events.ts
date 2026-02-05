import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { eventsV1Api, coreV1Api } from "../k8s-client.js";

const LIST_EVENTS_TOOL: Tool = {
    name: "list_events",
    description: "List events. Filters: namespace, involved_object, event_type (Normal/Warning).",
    inputSchema: {
        type: "object",
        properties: {
            namespace: { type: "string", description: "Namespace" },
            involved_object_name: { type: "string", description: "Name of the object involved" },
            event_type: { type: "string", description: "Type: Normal or Warning" }
        }
    }
};

export const eventTools: Tool[] = [LIST_EVENTS_TOOL];

export async function handleEventTool(name: string, args: any) {
    const namespace = args.namespace || "default";

    switch (name) {
        case "list_events": {
            // We can use field selectors for type and involvedObject.
            let fieldSelectors = [];
            if (args.involved_object_name) {
                fieldSelectors.push(`involvedObject.name=${args.involved_object_name}`);
            }
            if (args.event_type) {
                fieldSelectors.push(`type=${args.event_type}`);
            }

            const fieldSelector = fieldSelectors.length > 0 ? fieldSelectors.join(",") : undefined;

            // Note: eventsV1Api is better for pure events, but coreV1Api.listNamespacedEvent is the classic one which is often simpler and contains the same info.
            // Let's use corev1 for compatibility as events.k8s.io is sometimes not as fully populated or has different structure.
            const { body } = await coreV1Api.listNamespacedEvent(
                namespace, undefined, undefined, undefined, fieldSelector
            );

            const events = body.items.map(e => ({
                reason: e.reason,
                message: e.message,
                type: e.type,
                object: `${e.involvedObject.kind}/${e.involvedObject.name}`,
                count: e.count,
                firstTimestamp: e.firstTimestamp,
                lastTimestamp: e.lastTimestamp
            }));

            return {
                content: [{ type: "text", text: JSON.stringify(events, null, 2) }]
            };
        }

        default:
            return null;
    }
}
