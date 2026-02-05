#!/usr/bin/env node
import 'dotenv/config';
import { spawn } from 'child_process';
import { Groq } from 'groq-sdk';
import * as readline from 'readline';

const groq = new Groq({ apiKey: process.env.GROQ_API_KEY });

const serverProcess = spawn('node', ['dist/main.js'], {
    stdio: ['pipe', 'pipe', 'inherit']
});

let messageId = 1;
const conversationHistory: any[] = [];
let availableTools: any[] = [];

// Initialize MCP server
serverProcess.stdin.write(JSON.stringify({
    jsonrpc: '2.0',
    id: messageId++,
    method: 'initialize',
    params: {
        protocolVersion: '2024-11-05',
        capabilities: {},
        clientInfo: { name: 'k8s-chat', version: '1.0.0' }
    }
}) + '\n');

// Get tools list
setTimeout(() => {
    serverProcess.stdin.write(JSON.stringify({
        jsonrpc: '2.0',
        id: messageId++,
        method: 'tools/list'
    }) + '\n');
}, 100);

// Handle server responses
serverProcess.stdout.on('data', (data) => {
    const lines = data.toString().split('\n').filter((l: string) => l.trim());
    lines.forEach((line: string) => {
        try {
            const response = JSON.parse(line);
            if (response.result?.tools) {
                availableTools = response.result.tools;
                console.log('\n🚀 Kubernetes AI Assistant Ready!');
                console.log('Ask me anything about your cluster in natural language.\n');
                rl.prompt();
            }
        } catch (e) {
            // Ignore non-JSON
        }
    });
});

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    prompt: 'You: '
});

async function chat(userMessage: string) {
    conversationHistory.push({ role: 'user', content: userMessage });

    const tools = availableTools.map(t => ({
        type: 'function',
        function: {
            name: t.name,
            description: t.description,
            parameters: t.inputSchema
        }
    }));

    try {
        const response = await groq.chat.completions.create({
            model: 'llama-3.3-70b-versatile',
            messages: [
                {
                    role: 'system',
                    content: 'You are a helpful Kubernetes assistant. Use the available tools to answer questions about the cluster. Be concise and friendly.'
                },
                ...conversationHistory
            ],
            tools: tools as any,
            tool_choice: 'auto',
            temperature: 0.3
        });

        const message = response.choices[0].message;

        if (message.tool_calls) {
            // Execute tool calls
            const toolResults: string[] = [];

            for (const toolCall of message.tool_calls) {
                const toolName = toolCall.function.name;
                const toolArgs = JSON.parse(toolCall.function.arguments);

                console.log(`\n🔧 Calling ${toolName}...`);

                const result = await callMCPTool(toolName, toolArgs);
                toolResults.push(result);
            }

            // Get final response with tool results
            conversationHistory.push(message);
            conversationHistory.push({
                role: 'tool',
                content: toolResults.join('\n\n'),
                tool_call_id: message.tool_calls[0].id
            });

            const finalResponse = await groq.chat.completions.create({
                model: 'llama-3.3-70b-versatile',
                messages: [
                    {
                        role: 'system',
                        content: 'You are a helpful Kubernetes assistant. Summarize the tool results in a friendly way.'
                    },
                    ...conversationHistory
                ],
                temperature: 0.3
            });

            const answer = finalResponse.choices[0].message.content;
            console.log(`\nAssistant: ${answer}\n`);
            conversationHistory.push({ role: 'assistant', content: answer });
        } else {
            const answer = message.content || 'I need more information.';
            console.log(`\nAssistant: ${answer}\n`);
            conversationHistory.push({ role: 'assistant', content: answer });
        }
    } catch (error: any) {
        console.error(`\n❌ Error: ${error.message}\n`);
    }

    rl.prompt();
}

function callMCPTool(name: string, args: any): Promise<string> {
    return new Promise((resolve) => {
        const id = messageId++;

        const handler = (data: Buffer) => {
            const lines = data.toString().split('\n').filter((l: string) => l.trim());
            lines.forEach((line: string) => {
                try {
                    const response = JSON.parse(line);
                    if (response.id === id && response.result?.content) {
                        serverProcess.stdout.removeListener('data', handler);
                        resolve(response.result.content[0].text);
                    }
                } catch (e) {
                    // Ignore
                }
            });
        };

        serverProcess.stdout.on('data', handler);

        serverProcess.stdin.write(JSON.stringify({
            jsonrpc: '2.0',
            id,
            method: 'tools/call',
            params: { name, arguments: args }
        }) + '\n');
    });
}

rl.on('line', async (line: string) => {
    const trimmed = line.trim();

    if (trimmed === 'exit' || trimmed === 'quit') {
        serverProcess.kill();
        process.exit(0);
    }

    if (trimmed) {
        await chat(trimmed);
    } else {
        rl.prompt();
    }
});

rl.on('close', () => {
    serverProcess.kill();
    process.exit(0);
});
