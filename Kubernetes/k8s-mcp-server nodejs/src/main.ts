import 'dotenv/config';
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
    CallToolRequestSchema,
    ListToolsRequestSchema,
    Tool,
} from "@modelcontextprotocol/sdk/types.js";

// Tool Imports
import { podTools, handlePodTool } from "./tools/pods.js";
import { nodeTools, handleNodeTool } from "./tools/nodes.js";
import { deploymentTools, handleDeploymentTool } from "./tools/deployments.js";
import { serviceTools, handleServiceTool } from "./tools/services.js";
import { namespaceTools, handleNamespaceTool } from "./tools/namespaces.js";
import { eventTools, handleEventTool } from "./tools/events.js";
// Logs are integrated in pods, logTools is a placeholder/empty
import { logTools, handleLogTool } from "./tools/logs.js";
import { aiTools, handleAiTool } from "./tools/ai_diagnostics.js";

// Resource and Prompt Imports
import { registerClusterResources } from "./resources/cluster-overview.js";
import { registerDiagnosticsPrompts } from "./prompts/diagnostics.js";

/**
 * Kubernetes MCP Server
 */
async function main() {
    const server = new Server(
        {
            name: "k8s-mcp-server",
            version: "1.0.0",
        },
        {
            capabilities: {
                tools: {},
                resources: {},
                prompts: {},
            },
        }
    );

    // Aggregate all tools
    const ALL_TOOLS: Tool[] = [
        ...podTools,
        ...nodeTools,
        ...deploymentTools,
        ...serviceTools,
        ...namespaceTools,
        ...eventTools,
        ...logTools,
        ...aiTools
    ];

    // List Tools Handler
    server.setRequestHandler(ListToolsRequestSchema, async () => {
        return {
            tools: ALL_TOOLS,
        };
    });

    // Call Tool Handler
    server.setRequestHandler(CallToolRequestSchema, async (request) => {
        const { name, arguments: args } = request.params;

        try {
            // Dispatch to specific handlers
            let result = await handlePodTool(name, args);
            if (result) return result;

            result = await handleNodeTool(name, args);
            if (result) return result;

            result = await handleDeploymentTool(name, args);
            if (result) return result;

            result = await handleServiceTool(name, args);
            if (result) return result;

            result = await handleNamespaceTool(name, args);
            if (result) return result;

            result = await handleEventTool(name, args);
            if (result) return result;

            result = await handleLogTool(name, args);
            if (result) return result;

            result = await handleAiTool(name, args);
            if (result) return result;

            throw new Error(`Tool not found: ${name}`);
        } catch (error: any) {
            // Ensure we return a clean error message, not a raw stack trace if possible, 
            // though MCP protocol allows error returns.
            // User requirements: "All errors ... caught, and a human-readable error message returned"
            // We'll wrap it in a content error or throw simplified error.
            // Usually throwing an Error in the handler results in an MCP error response.
            // Let's formatting it slightly better if it's a known K8s error.
            const errorMessage = error?.body?.message || error.message || String(error);
            throw new Error(`Kubernetes API Error: ${errorMessage}`);
        }
    });

    // Register Resources and Prompts
    registerClusterResources(server);
    registerDiagnosticsPrompts(server);

    // Connect Transport
    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("Kubernetes MCP Server running on stdio");
}

main().catch((error) => {
    console.error("Server error:", error);
    process.exit(1);
});
