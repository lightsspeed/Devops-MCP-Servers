import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { coreV1Api } from "../k8s-client.js";

const LIST_SERVICES_TOOL: Tool = {
    name: "list_services",
    description: "List services.",
    inputSchema: {
        type: "object",
        properties: {
            namespace: { type: "string", description: "Namespace" },
            label_selector: { type: "string", description: "Label selector" }
        }
    }
};

const GET_SERVICE_DETAILS_TOOL: Tool = {
    name: "get_service_details",
    description: "Full service spec including endpoints.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Service name" },
            namespace: { type: "string", description: "Namespace" }
        },
        required: ["name"]
    }
};

export const serviceTools: Tool[] = [LIST_SERVICES_TOOL, GET_SERVICE_DETAILS_TOOL];

export async function handleServiceTool(name: string, args: any) {
    const namespace = args.namespace || "default";

    switch (name) {
        case "list_services": {
            const { body } = await coreV1Api.listNamespacedService(
                namespace, undefined, undefined, undefined, undefined, args.label_selector
            );
            const services = body.items.map(s => ({
                name: s.metadata?.name,
                namespace: s.metadata?.namespace,
                type: s.spec?.type,
                clusterIP: s.spec?.clusterIP,
                ports: s.spec?.ports?.map(p => `${p.port}:${p.targetPort}/${p.protocol}`).join(", "),
                selector: s.spec?.selector
            }));
            return {
                content: [{ type: "text", text: JSON.stringify(services, null, 2) }]
            };
        }

        case "get_service_details": {
            const { body } = await coreV1Api.readNamespacedService(args.name, namespace);
            return {
                content: [{ type: "text", text: JSON.stringify(body, null, 2) }]
            };
        }

        default:
            return null;
    }
}
