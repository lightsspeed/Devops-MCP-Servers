import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { ListToolsResultSchema, CallToolResultSchema } from "@modelcontextprotocol/sdk/types.js";

/**
 * Integration Test Script
 * Connects to the local MCP server (running as a subprocess) and executes tools against the active Kubernetes cluster.
 */
async function runTests() {
    console.log("Starting Kubernetes MCP Server Integration Test...");

    // 1. Start setup
    const transport = new StdioClientTransport({
        command: "npx",
        args: ["-y", "tsx", "src/main.ts"]
    });

    const client = new Client(
        {
            name: "test-client",
            version: "1.0.0",
        },
        {
            capabilities: {},
        }
    );

    try {
        console.log("Connecting to server...");
        await client.connect(transport);
        console.log("Connected.");

        // 2. List Tools
        console.log("\n--- Listing Tools ---");
        const tools = await client.listTools();
        console.log(`Found ${tools.tools.length} tools.`);
        tools.tools.forEach(t => console.log(`- ${t.name}`));

        // 3. Test: list_nodes
        console.log("\n--- Testing: list_nodes ---");
        const nodesRef = await client.callTool({
            name: "list_nodes",
            arguments: {}
        });
        console.log("Result:", JSON.stringify(nodesRef, null, 2).slice(0, 500) + "...");

        // Parse result to get a node name for details test
        // content[0].text is the JSON string
        // @ts-ignore
        const nodesData = JSON.parse(nodesRef.content[0].text);
        const firstNodeName = nodesData[0]?.name;

        if (firstNodeName) {
            console.log(`\n--- Testing: get_node_details (${firstNodeName}) ---`);
            const nodeDetails = await client.callTool({
                name: "get_node_details",
                arguments: { name: firstNodeName }
            });
            console.log("Result (Head):", typeof nodeDetails);
        } else {
            console.warn("No nodes found to test details.");
        }

        // 4. Test: list_namespaces
        console.log("\n--- Testing: list_namespaces ---");
        const nsRef = await client.callTool({
            name: "list_namespaces",
            arguments: {}
        });
        // @ts-ignore
        const namespaces = JSON.parse(nsRef.content[0].text);
        console.log(`Found ${namespaces.length} namespaces.`);

        // 5. Test: list_pods (in default namespace)
        console.log("\n--- Testing: list_pods (default) ---");
        const podsRef = await client.callTool({
            name: "list_pods",
            arguments: { namespace: "default" }
        });
        // @ts-ignore
        const pods = JSON.parse(podsRef.content[0].text);
        console.log(`Found ${pods.length} pods in default namespace.`);

        // 6. Test: list_services (kube-system is usually populated)
        console.log("\n--- Testing: list_services (kube-system) ---");
        const svcRef = await client.callTool({
            name: "list_services",
            arguments: { namespace: "kube-system" }
        });
        // @ts-ignore
        const services = JSON.parse(svcRef.content[0].text);
        console.log(`Found ${services.length} services in kube-system.`);

    } catch (error) {
        console.error("Test failed:", error);
        process.exit(1);
    } finally {
        console.log("\nClosing connection...");
        await client.close();
        console.log("Done.");
    }
}

runTests().catch(console.error);
