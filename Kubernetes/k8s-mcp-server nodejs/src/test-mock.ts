import { K8sClient, k8sClient } from "./k8s-client.js";
import { handlePodTool } from "./tools/pods.js";
import { handleNodeTool } from "./tools/nodes.js";
import { handleDeploymentTool } from "./tools/deployments.js";

// Mock Data
const MOCK_PODS = {
    body: {
        items: [
            {
                metadata: { name: "test-pod", namespace: "default", creationTimestamp: new Date() },
                status: { phase: "Running", containerStatuses: [{ restartCount: 0 }] },
                spec: { nodeName: "minikube" }
            }
        ]
    }
};

const MOCK_NODES = {
    body: {
        items: [
            {
                metadata: { name: "minikube", labels: { "node-role.kubernetes.io/control-plane": "" } },
                status: {
                    conditions: [{ type: "Ready", status: "True" }],
                    nodeInfo: { kubeletVersion: "v1.30.0", osImage: "Linux" }
                }
            }
        ]
    }
};

const MOCK_DEPLOYMENTS = {
    body: {
        items: [
            {
                metadata: { name: "test-deploy", namespace: "default", creationTimestamp: new Date() },
                spec: { replicas: 3 },
                status: { readyReplicas: 3, availableReplicas: 3 }
            }
        ]
    }
};

// Mock Client Implementation
class MockK8sClient {
    public coreV1Api = {
        listNamespacedPod: async () => MOCK_PODS,
        readNamespacedPod: async (name: string) => ({ body: MOCK_PODS.body.items[0] }),
        listNode: async () => MOCK_NODES,
        readNode: async () => ({ body: MOCK_NODES.body.items[0] }),
        deleteNamespacedPod: async () => ({}),
        readNamespacedPodLog: async () => ({ body: "Fake logs" })
    };

    public appsV1Api = {
        listNamespacedDeployment: async () => MOCK_DEPLOYMENTS,
        readNamespacedDeployment: async () => ({ body: MOCK_DEPLOYMENTS.body.items[0] }),
        patchNamespacedDeployment: async () => ({})
    };

    public eventsV1Api = {}; // Not used in this subset
}

async function runMockTests() {
    console.log("Starting Mock Tests...");

    // Inject Mock
    // @ts-ignore - Partial mock
    K8sClient.setInstance(new MockK8sClient());

    try {
        // 1. Test list_pods
        console.log("Testing list_pods...");
        const pods = await handlePodTool("list_pods", { namespace: "default" });
        const parsedPods = JSON.parse(pods?.content[0].text as string);
        if (parsedPods[0].name !== "test-pod") throw new Error("list_pods failed");
        console.log("PASS: list_pods");

        // 2. Test get_pod_details
        console.log("Testing get_pod_details...");
        const podDetail = await handlePodTool("get_pod_details", { name: "test-pod" });
        if (!podDetail?.content[0].text.includes("test-pod")) throw new Error("get_pod_details failed");
        console.log("PASS: get_pod_details");

        // 3. Test list_nodes
        console.log("Testing list_nodes...");
        const nodes = await handleNodeTool("list_nodes", {});
        const parsedNodes = JSON.parse(nodes?.content[0].text as string);
        if (parsedNodes[0].name !== "minikube") throw new Error("list_nodes failed");
        console.log("PASS: list_nodes");

        // 4. Test list_deployments
        console.log("Testing list_deployments...");
        const deploys = await handleDeploymentTool("list_deployments", { namespace: "default" });
        const parsedDeploys = JSON.parse(deploys?.content[0].text as string);
        if (parsedDeploys[0].name !== "test-deploy") throw new Error("list_deployments failed");
        console.log("PASS: list_deployments");

        console.log("\nAll mock tests passed successfully!");
    } catch (e) {
        console.error("Mock tests failed:", e);
        process.exit(1);
    }
}

runMockTests();
