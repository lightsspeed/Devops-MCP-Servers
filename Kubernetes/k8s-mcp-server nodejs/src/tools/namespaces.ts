import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { coreV1Api } from "../k8s-client.js";

const LIST_NAMESPACES_TOOL: Tool = {
    name: "list_namespaces",
    description: "List all namespaces.",
    inputSchema: {
        type: "object",
        properties: {
            label_selector: { type: "string", description: "Label selector" }
        }
    }
};

export const namespaceTools: Tool[] = [LIST_NAMESPACES_TOOL];

export async function handleNamespaceTool(name: string, args: any) {
    switch (name) {
        case "list_namespaces": {
            const { body } = await coreV1Api.listNamespace(
                undefined, undefined, undefined, undefined, args.label_selector
            );
            const namespaces = body.items.map(ns => ({
                name: ns.metadata?.name,
                status: ns.status?.phase,
                labels: ns.metadata?.labels
            }));
            return {
                content: [{ type: "text", text: JSON.stringify(namespaces, null, 2) }]
            };
        }

        default:
            return null;
    }
}
