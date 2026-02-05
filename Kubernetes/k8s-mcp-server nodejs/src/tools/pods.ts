import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { coreV1Api } from "../k8s-client.js";

const LIST_PODS_TOOL: Tool = {
    name: "list_pods",
    description: "List all pods. Filters: namespace, label_selector, status (Running/Pending/Failed/Succeeded).",
    inputSchema: {
        type: "object",
        properties: {
            namespace: { type: "string", description: "Namespace" },
            label_selector: { type: "string", description: "Label selector" },
            field_selector: { type: "string", description: "Field selector" },
            status: { type: "string", description: "Filter by status phase (Running, Pending, etc.)" }
        }
    }
};

const GET_POD_DETAILS_TOOL: Tool = {
    name: "get_pod_details",
    description: "Full details of a single pod.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Pod name" },
            namespace: { type: "string", description: "Namespace" }
        },
        required: ["name"]
    }
};

const GET_POD_LOGS_TOOL: Tool = {
    name: "get_pod_logs",
    description: "Fetch logs for a pod/container.",
    inputSchema: {
        type: "object",
        properties: {
            pod_name: { type: "string", description: "Pod name" },
            namespace: { type: "string", description: "Namespace" },
            container_name: { type: "string", description: "Container name (optional)" },
            tail_lines: { type: "number", description: "Number of lines to show from the end" },
            since_seconds: { type: "number", description: "Logs since N seconds ago" }
        },
        required: ["pod_name"]
    }
};

const RESTART_POD_TOOL: Tool = {
    name: "restart_pod",
    description: "Delete a pod by name to trigger restart. Requires confirm: true.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Pod name" },
            namespace: { type: "string", description: "Namespace" },
            confirm: { type: "boolean", description: "Confirmation flag (MUST be true)" }
        },
        required: ["name", "confirm"]
    }
};

export const podTools: Tool[] = [LIST_PODS_TOOL, GET_POD_DETAILS_TOOL, GET_POD_LOGS_TOOL, RESTART_POD_TOOL];

export async function handlePodTool(name: string, args: any) {
    const namespace = args.namespace || "default";

    switch (name) {
        case "list_pods": {
            // Create field selector for status if provided
            let fieldSelector = args.field_selector;
            if (args.status) {
                const statusSelector = `status.phase=${args.status}`;
                fieldSelector = fieldSelector ? `${fieldSelector},${statusSelector}` : statusSelector;
            }

            const { body } = await coreV1Api.listNamespacedPod(
                namespace, undefined, undefined, undefined, fieldSelector, args.label_selector
            );

            const pods = body.items.map(pod => ({
                name: pod.metadata?.name,
                namespace: pod.metadata?.namespace,
                status: pod.status?.phase,
                restarts: pod.status?.containerStatuses?.reduce((acc, cs) => acc + cs.restartCount, 0) || 0,
                age: pod.metadata?.creationTimestamp,
                node: pod.spec?.nodeName
            }));

            return {
                content: [{ type: "text", text: JSON.stringify(pods, null, 2) }]
            };
        }

        case "get_pod_details": {
            const { body } = await coreV1Api.readNamespacedPod(args.name, namespace);
            if (body.spec?.containers) {
                body.spec.containers.forEach(c => {
                    c.env?.forEach(e => {
                        if (e.value && /SECRET|TOKEN|PASSWORD|KEY|CREDENTIAL/i.test(e.name)) {
                            e.value = "[REDACTED]";
                        }
                    });
                });
            }
            return {
                content: [{ type: "text", text: JSON.stringify(body, null, 2) }]
            };
        }

        case "get_pod_logs": {
            // readNamespacedPodLog returns a string if configured, but client-node types can be tricky.
            // We assume it returns string body.
            const logs = await coreV1Api.readNamespacedPodLog(
                args.pod_name,
                namespace,
                args.container_name,
                false, // follow
                undefined, // limitBytes
                undefined, // pretty
                args.since_seconds,
                args.tail_lines
            );

            return {
                content: [{ type: "text", text: typeof logs.body === 'string' ? logs.body : JSON.stringify(logs.body) }]
            };
        }

        case "restart_pod": {
            if (args.confirm !== true) {
                throw new Error("Operation requires confirm: true");
            }
            await coreV1Api.deleteNamespacedPod(args.name, namespace);
            return {
                content: [{ type: "text", text: `Pod ${args.name} in namespace ${namespace} deleted.` }]
            };
        }

        default:
            return null;
    }
}
