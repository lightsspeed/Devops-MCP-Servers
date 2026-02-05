import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { Resource } from "@modelcontextprotocol/sdk/types.js";
import { ListResourcesRequestSchema, ReadResourceRequestSchema } from "@modelcontextprotocol/sdk/types.js";
import { coreV1Api } from "../k8s-client.js";

const CLUSTER_SUMMARY_URI = "k8s://cluster/summary";
const CLUSTER_UNHEALTHY_URI = "k8s://cluster/unhealthy";
const NODES_STATUS_URI = "k8s://nodes/status";

const RESOURCES: Resource[] = [
    {
        uri: CLUSTER_SUMMARY_URI,
        name: "Cluster Summary",
        mimeType: "application/json",
        description: "Overview of cluster nodes, pods, and namespaces."
    },
    {
        uri: CLUSTER_UNHEALTHY_URI,
        name: "Unhealthy Workloads",
        mimeType: "application/json",
        description: "List of unhealthy pods and recent warning events."
    },
    {
        uri: NODES_STATUS_URI,
        name: "Node Status",
        mimeType: "application/json",
        description: "Status and conditions of all nodes."
    }
];

export function registerClusterResources(server: Server) {
    server.setRequestHandler(ListResourcesRequestSchema, async () => ({
        resources: RESOURCES
    }));

    server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
        switch (request.params.uri) {
            case CLUSTER_SUMMARY_URI: {
                const [nodesRes, podsRes, nsRes] = await Promise.all([
                    coreV1Api.listNode(),
                    coreV1Api.listPodForAllNamespaces(),
                    coreV1Api.listNamespace()
                ]);

                const podPhases = podsRes.body.items.reduce((acc, pod) => {
                    const phase = pod.status?.phase || "Unknown";
                    acc[phase] = (acc[phase] || 0) + 1;
                    return acc;
                }, {} as Record<string, number>);

                return {
                    contents: [{
                        uri: request.params.uri,
                        mimeType: "application/json",
                        text: JSON.stringify({
                            nodeCount: nodesRes.body.items.length,
                            totalPods: podsRes.body.items.length,
                            podPhases,
                            namespaceCount: nsRes.body.items.length
                        }, null, 2)
                    }]
                };
            }

            case CLUSTER_UNHEALTHY_URI: {
                const [podsRes, eventsRes] = await Promise.all([
                    coreV1Api.listPodForAllNamespaces(),
                    coreV1Api.listEventForAllNamespaces() // Warning: can be large. Ideally filter by type=Warning.
                ]);

                const unhealthyPods = podsRes.body.items
                    .filter(p => {
                        const phase = p.status?.phase;
                        return phase !== 'Running' && phase !== 'Succeeded';
                    })
                    .map(p => `${p.metadata?.namespace}/${p.metadata?.name} (${p.status?.phase})`);

                // Filter events for last 1 hour and type Warning. 
                // Note: listEventForAllNamespaces doesn't support field selector easily in all client versions without options, 
                // so we filter client side for safety or check if we can pass fieldSelector.
                // We will do client side optimization for simplicity here unless listEventForAllNamespaces takes options.
                // It takes `fieldSelector` as arg 5.
                // Let's re-fetch efficiently.
                const oneHourAgo = new Date(Date.now() - 60 * 60 * 1000);

                const warningEventsRes = await coreV1Api.listEventForAllNamespaces(
                    undefined, undefined, undefined, "type=Warning"
                );

                const recentWarnings = warningEventsRes.body.items
                    .filter(e => {
                        const lastTimestamp = e.lastTimestamp || e.firstTimestamp;
                        return lastTimestamp && new Date(lastTimestamp) > oneHourAgo;
                    })
                    .map(e => ({
                        namespace: e.metadata?.namespace,
                        object: `${e.involvedObject.kind}/${e.involvedObject.name}`,
                        reason: e.reason,
                        message: e.message,
                        count: e.count
                    }));

                return {
                    contents: [{
                        uri: request.params.uri,
                        mimeType: "application/json",
                        text: JSON.stringify({
                            unhealthyPods,
                            recentWarningEvents: recentWarnings
                        }, null, 2)
                    }]
                };
            }

            case NODES_STATUS_URI: {
                const { body } = await coreV1Api.listNode();
                const nodeStatus = body.items.map(n => {
                    const ready = n.status?.conditions?.find(c => c.type === 'Ready');
                    const memoryPressure = n.status?.conditions?.find(c => c.type === 'MemoryPressure');
                    const diskPressure = n.status?.conditions?.find(c => c.type === 'DiskPressure');
                    const pidPressure = n.status?.conditions?.find(c => c.type === 'PIDPressure');

                    return {
                        name: n.metadata?.name,
                        ready: ready?.status === 'True',
                        conditions: {
                            MemoryPressure: memoryPressure?.status === 'True',
                            DiskPressure: diskPressure?.status === 'True',
                            PIDPressure: pidPressure?.status === 'True'
                        }
                    };
                });

                return {
                    contents: [{
                        uri: request.params.uri,
                        mimeType: "application/json",
                        text: JSON.stringify(nodeStatus, null, 2)
                    }]
                };
            }

            default:
                throw new Error("Resource not found");
        }
    });
}
