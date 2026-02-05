import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { ListPromptsRequestSchema, GetPromptRequestSchema } from "@modelcontextprotocol/sdk/types.js";

export function registerDiagnosticsPrompts(server: Server) {
    server.setRequestHandler(ListPromptsRequestSchema, async () => ({
        prompts: [
            {
                name: "diagnose_pod",
                description: "Generate a diagnostic plan for a pod.",
                arguments: [
                    { name: "pod_name", description: "Name of the pod", required: true },
                    { name: "namespace", description: "Namespace", required: false }
                ]
            },
            {
                name: "cluster_health_check",
                description: "Runbook for checking cluster health.",
                arguments: []
            },
            {
                name: "scaling_review",
                description: "Review deployment scaling status.",
                arguments: [
                    { name: "deployment_name", description: "Deployment Name", required: true },
                    { name: "namespace", description: "Namespace", required: false }
                ]
            }
        ]
    }));

    server.setRequestHandler(GetPromptRequestSchema, async (request) => {
        const name = request.params.name;
        const args = request.params.arguments || {};

        if (name === "diagnose_pod") {
            const podName = args.pod_name;
            const namespace = args.namespace || "default";
            return {
                messages: [
                    {
                        role: "user",
                        content: {
                            type: "text",
                            text: `Diagnose the pod '${podName}' in namespace '${namespace}'. Follow these steps:\n1. Check the pod details (status, conditions, restarts).\n2. Fetch recent logs for the pod (and its containers).\n3. List warning events involving this pod.\n4. Check the status of the node this pod is scheduled on.\n5. Summarize findings and suggest fixes.`
                        }
                    }
                ]
            };
        }

        if (name === "cluster_health_check") {
            return {
                messages: [
                    {
                        role: "user",
                        content: {
                            type: "text",
                            text: `Perform a comprehensive health check of the Kubernetes cluster:\n1. List all nodes and identify any that are NotReady.\n2. List all pods not in 'Running' or 'Succeeded' state across all namespaces.\n3. List recent 'Warning' events (last 1 hour).\n4. Check resource usage if metrics are available (via metrics server or node allocatable).\n5. Provide a summary of the cluster's health status.`
                        }
                    }
                ]
            };
        }

        if (name === "scaling_review") {
            const deploymentName = args.deployment_name;
            const namespace = args.namespace || "default";
            return {
                messages: [
                    {
                        role: "user",
                        content: {
                            type: "text",
                            text: `Review the scaling status of deployment '${deploymentName}' in namespace '${namespace}':\n1. Check the current deployment details (replicas desired vs ready).\n2. Check for any events related to scaling (ReplicaSet events).\n3. Analyze if current replica count matches load requirements (if HPA is active/visible, otherwise assume based on current status).\n4. Recommend if safe to scale down or if scale up is needed based on available signals.`
                        }
                    }
                ]
            };
        }

        throw new Error("Prompt not found");
    });
}
