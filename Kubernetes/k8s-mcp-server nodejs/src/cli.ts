#!/usr/bin/env node
import 'dotenv/config';
import { spawn } from 'child_process';
import * as readline from 'readline';

const serverProcess = spawn('node', ['dist/main.js'], {
    stdio: ['pipe', 'pipe', 'inherit']
});

let messageId = 1;

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    prompt: 'k8s> '
});

// Handle server responses
serverProcess.stdout.on('data', (data) => {
    const lines = data.toString().split('\n').filter((l: string) => l.trim());
    lines.forEach((line: string) => {
        try {
            const response = JSON.parse(line);
            if (response.result?.content) {
                console.log('\n' + response.result.content[0].text + '\n');
            } else if (response.result?.tools) {
                console.log('\nAvailable tools:');
                response.result.tools.forEach((t: any) => console.log(`  - ${t.name}: ${t.description}`));
                console.log();
            } else if (response.error) {
                console.error('\nError:', response.error.message + '\n');
            }
        } catch (e) {
            // Ignore non-JSON lines (like startup messages)
        }
    });
    rl.prompt();
});

// Send initialize
serverProcess.stdin.write(JSON.stringify({
    jsonrpc: '2.0',
    id: messageId++,
    method: 'initialize',
    params: {
        protocolVersion: '2024-11-05',
        capabilities: {},
        clientInfo: { name: 'k8s-cli', version: '1.0.0' }
    }
}) + '\n');

console.log('Kubernetes MCP CLI');
console.log('Commands:');
console.log('  list tools          - Show available tools');
console.log('  call <tool> <json>  - Call a tool with JSON arguments');
console.log('  exit                - Quit');
console.log();

rl.prompt();

rl.on('line', (line: string) => {
    const trimmed = line.trim();

    if (trimmed === 'exit') {
        serverProcess.kill();
        process.exit(0);
    }

    if (trimmed === 'list tools') {
        serverProcess.stdin.write(JSON.stringify({
            jsonrpc: '2.0',
            id: messageId++,
            method: 'tools/list'
        }) + '\n');
        return;
    }

    if (trimmed.startsWith('call ')) {
        const parts = trimmed.substring(5).split(' ');
        const toolName = parts[0];
        const argsJson = parts.slice(1).join(' ') || '{}';

        try {
            const args = JSON.parse(argsJson);
            serverProcess.stdin.write(JSON.stringify({
                jsonrpc: '2.0',
                id: messageId++,
                method: 'tools/call',
                params: { name: toolName, arguments: args }
            }) + '\n');
        } catch (e) {
            console.error('Invalid JSON arguments\n');
            rl.prompt();
        }
        return;
    }

    console.log('Unknown command. Try "list tools" or "call <tool> <json>"\n');
    rl.prompt();
});

rl.on('close', () => {
    serverProcess.kill();
    process.exit(0);
});
