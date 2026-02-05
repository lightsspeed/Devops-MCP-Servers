import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { appsV1Api } from "../k8s-client.js";

const LIST_DEPLOYMENTS_TOOL: Tool = {
    name: "list_deployments",
    description: "List deployments.",
    inputSchema: {
        type: "object",
        properties: {
            namespace: { type: "string", description: "Namespace" },
            label_selector: { type: "string", description: "Label selector" }
        }
    }
};

const GET_DEPLOYMENT_DETAILS_TOOL: Tool = {
    name: "get_deployment_details",
    description: "Full deployment spec.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Deployment name" },
            namespace: { type: "string", description: "Namespace" }
        },
        required: ["name"]
    }
};

const SCALE_DEPLOYMENT_TOOL: Tool = {
    name: "scale_deployment",
    description: "Scale a deployment. Requires confirm: true.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Deployment name" },
            namespace: { type: "string", description: "Namespace" },
            replicas: { type: "number", description: "Target number of replicas" },
            confirm: { type: "boolean", description: "Confirmation flag" }
        },
        required: ["name", "replicas", "confirm"]
    }
};

export const deploymentTools: Tool[] = [LIST_DEPLOYMENTS_TOOL, GET_DEPLOYMENT_DETAILS_TOOL, SCALE_DEPLOYMENT_TOOL];

export async function handleDeploymentTool(name: string, args: any) {
    const namespace = args.namespace || "default";

    switch (name) {
        case "list_deployments": {
            const { body } = await appsV1Api.listNamespacedDeployment(
                namespace, undefined, undefined, undefined, undefined, args.label_selector
            );
            const deployments = body.items.map(d => ({
                name: d.metadata?.name,
                namespace: d.metadata?.namespace,
                replicas: `${d.status?.readyReplicas || 0}/${d.spec?.replicas || 0} (ready/desired)`,
                available: d.status?.availableReplicas || 0,
                age: d.metadata?.creationTimestamp
            }));
            return {
                content: [{ type: "text", text: JSON.stringify(deployments, null, 2) }]
            };
        }

        case "get_deployment_details": {
            const { body } = await appsV1Api.readNamespacedDeployment(args.name, namespace);
            // Redaction
            if (body.spec?.template?.spec?.containers) {
                body.spec.template.spec.containers.forEach(c => {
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

        case "scale_deployment": {
            if (args.confirm !== true) {
                throw new Error("Operation requires confirm: true");
            }

            const patch = [
                { op: "replace", path: "/spec/replicas", value: args.replicas }
            ];

            // Using patchNamespacedDeploymentScale or general patch
            // client-node has patchNamespacedDeployment
            const options = { "headers": { "Content-type": "application/json-patch+json" } };

            await appsV1Api.patchNamespacedDeployment(
                args.name,
                namespace,
                patch,
                undefined,
                undefined,
                undefined,
                undefined,
                undefined,
                options
            );

            return {
                content: [{ type: "text", text: `Scaled deployment ${args.name} in ${namespace} to ${args.replicas} replicas.` }]
            };
        }

        default:
            return null;
    }
}
