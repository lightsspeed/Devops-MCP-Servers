# Kubernetes MCP Server

A Model Context Protocol (MCP) server that exposes Kubernetes cluster monitoring and management capabilities.

## Features

- **Tools**: List/Get Pods, Nodes, Deployments, Services, Namespaces, Events.
- **Actions**: Pod Logs, Restart Pod (with confirmation), Scale Deployment (with confirmation).
- **AI Diagnostics**: Analyze pod failures using Groq AI (Llama 3).
- **Resources**: Cluster summary, unhealthy workloads list, node status.
- **Prompts**: `diagnose_pod`, `cluster_health_check`, `scaling_review`.

## Prerequisites

- Node.js v16+ (tested on v20+)
- `kubectl` configured with access to a cluster (or running in-cluster).
- Kubeconfig at `~/.kube/config` or `KUBECONFIG` env var set.

## Installation

1. Clone or download this repository.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Build the server:
   ```bash
   npm run build
   ```

## Configuration

 The server automatically uses your **current Kubernetes context**.
 - **Local Development**: Ensure `kubectl get nodes` works in your terminal.
 - **In-Cluster**: Ensure the Pod ServiceAccount has RBAC permissions (pods, nodes, deployments, services, events, namespaces).
 - **Groq AI (Optional)**: Set `GROQ_API_KEY` environment variable to enable the `analyze_pod` tool for AI-powered diagnostics.

## Usage

### Running Locally (stdio) with an MCP Client (e.g. Claude Desktop, Cursor)

Add the following to your MCP client configuration (e.g., `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "kubernetes": {
      "command": "node",
      "args": ["/absolute/path/to/k8s-mcp-server/dist/main.js"],
      "env": {
        "GROQ_API_KEY": "your-groq-api-key-here"
      }
    }
  }
}
```

Or use `tsx` for development without build steps:
```json
{
  "mcpServers": {
    "kubernetes": {
      "command": "npx",
      "args": ["-y", "tsx", "/absolute/path/to/k8s-mcp-server/src/main.ts"]
    }
  }
}
```

### Tools List

| Tool | Description |
|------|-------------|
| `list_pods` | List pods (filters: namespace, label_selector, status) |
| `get_pod_details` | Get full pod spec and status |
| `get_pod_logs` | Fetch logs from a pod |
| `restart_pod` | Delete a pod to trigger restart (`confirm: true` required) |
| `list_nodes` | List nodes with status and capacity |
| `get_node_details` | Get full node details |
| `list_deployments` | List deployments |
| `get_deployment_details` | Get deployment spec |
| `scale_deployment` | Scale a deployment (`confirm: true` required) |
| `list_services` | List services |
| `get_service_details` | Get service spec |
| `list_namespaces` | List namespaces |
| `list_events` | List events |
| `analyze_pod` | AI-powered pod failure analysis (requires `GROQ_API_KEY`) |

### Resources

- `k8s://cluster/summary`: JSON summary of cluster counts (nodes, pods, namespaces).
- `k8s://cluster/unhealthy`: JSON list of unhealthy pods and recent warning events.
- `k8s://nodes/status`: JSON status of all nodes.

### Prompts

- `diagnose_pod`: Step-by-step diagnostic plan for a specific pod.
- `cluster_health_check`: Comprehensive cluster health review.
- `scaling_review`: Review and advice on deployment scaling.

## Security

- **Secrets**: Environment variables containing sensitive keywords (SECRET, TOKEN, PASSWORD, KEY, CREDENTIAL) are redacted in output.
- **Destructive Actions**: `restart_pod` and `scale_deployment` require explicit confirmation.
- **Auth**: Uses standard client-go auth (kubeconfig / in-cluster). No tokens are logged or exposed.
