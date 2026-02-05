import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { Groq } from "groq-sdk";
import { coreV1Api } from "../k8s-client.js";

// Initialize Groq Client
// Note: Requires GROQ_API_KEY env var
const groq = new Groq({
    apiKey: process.env.GROQ_API_KEY
});

const ANALYZE_PROMPT = `
You remain a helpful Kubernetes expert. 
Analyze the provided Pod details, events, and logs to determine the root cause of the failure.
Provide a concise summary and a concrete fix.
`;

const DIAGNOSE_POD_TOOL: Tool = {
    name: "analyze_pod",
    description: "Analyze a pod's failure using AI (Groq). Fetches state, events, and logs automatically.",
    inputSchema: {
        type: "object",
        properties: {
            name: { type: "string", description: "Pod name" },
            namespace: { type: "string", description: "Namespace" }
        },
        required: ["name"]
    }
};

export const aiTools: Tool[] = [DIAGNOSE_POD_TOOL];

export async function handleAiTool(name: string, args: any) {
    if (name !== "analyze_pod") return null;

    if (!process.env.GROQ_API_KEY) {
        return {
            content: [{ type: "text", text: "Error: GROQ_API_KEY not found in environment variables. Please set it to use AI features." }]
        };
    }

    const namespace = args.namespace || "default";

    try {
        // 1. Fetch Pod Data
        // readNamespacedPodLog params: name, namespace, container, follow, insecureSkipTLSVerifyBackend, limitBytes, pretty, previous, sinceSeconds, tailLines, timestamps
        const [podRes, eventsRes, logsRes] = await Promise.allSettled([
            coreV1Api.readNamespacedPod(args.name, namespace),
            coreV1Api.listNamespacedEvent(namespace, undefined, undefined, undefined, `involvedObject.name=${args.name}`),
            coreV1Api.readNamespacedPodLog(args.name, namespace, undefined, false, undefined, undefined, undefined, undefined, undefined, 50)
        ]);

        const podStr = podRes.status === 'fulfilled' ? JSON.stringify(podRes.value.body.status, null, 2) : "Could not fetch pod status";
        const eventsStr = eventsRes.status === 'fulfilled' ? JSON.stringify(eventsRes.value.body.items.map(e => e.message), null, 2) : "Could not fetch events";
        const logsStr = logsRes.status === 'fulfilled' ? logsRes.value.body : "Could not fetch logs";

        // 2. Query Groq
        const completion = await groq.chat.completions.create({
            messages: [
                { role: "system", content: ANALYZE_PROMPT },
                {
                    role: "user", content: `
              Pod: ${args.name}
              Namespace: ${namespace}
              
              --- Status ---
              ${podStr}
              
              --- Recent Events ---
              ${eventsStr}
              
              --- Logs (Tail) ---
              ${logsStr}
              ` }
            ],
            model: "llama-3.3-70b-versatile",
            temperature: 0.2,
        });

        const analysis = completion.choices[0]?.message?.content || "No analysis returned.";

        return {
            content: [{ type: "text", text: analysis }]
        };

    } catch (err: any) {
        return {
            content: [{ type: "text", text: `AI Analysis Failed: ${err.message}` }]
        };
    }
}
