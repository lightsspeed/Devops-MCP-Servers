import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { coreV1Api } from "../k8s-client.js";

const LIST_NODES_TOOL: Tool = {
    name: "list_nodes",
    description: "List all nodes with status and capacity info.",
    inputSchema: {
        type: "object",
        properties: {}
    }
};

const GET_NODE_DETAILS_TOOL: Tool = {
    name: "get_node_details",
    description: "Full node spec and info.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Node name" }
        },
        required: ["name"]
    }
};

export const nodeTools: Tool[] = [LIST_NODES_TOOL, GET_NODE_DETAILS_TOOL];

export async function handleNodeTool(name: string, args: any) {
    switch (name) {
        case "list_nodes": {
            const { body } = await coreV1Api.listNode();
            const nodes = body.items.map(node => {
                const readyCond = node.status?.conditions?.find(c => c.type === "Ready");
                return {
                    name: node.metadata?.name,
                    status: readyCond?.status === "True" ? "Ready" : "NotReady",
                    roles: Object.keys(node.metadata?.labels || {})
                        .filter(l => l.startsWith("node-role.kubernetes.io/"))
                        .map(l => l.split("/")[1]),
                    version: node.status?.nodeInfo?.kubeletVersion,
                    os: node.status?.nodeInfo?.osImage,
                    instanceType: node.metadata?.labels?.["node.kubernetes.io/instance-type"]
                };
            });
            return {
                content: [{ type: "text", text: JSON.stringify(nodes, null, 2) }]
            };
        }

        case "get_node_details": {
            const { body } = await coreV1Api.readNode(args.name);
            return {
                content: [{ type: "text", text: JSON.stringify(body, null, 2) }]
            };
        }

        default:
            return null;
    }
}
