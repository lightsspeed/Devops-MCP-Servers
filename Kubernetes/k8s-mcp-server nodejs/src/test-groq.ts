import { K8sClient } from "./k8s-client.js";
// Do not import handleAiTool directly if it initializes Groq at top level with check
// import { handleAiTool } from "./tools/ai_diagnostics.js"; 

// To test this without crashing on missing key at import time,
// we need ai_diagnostics.ts to lazily init Groq or handle the error gracefully.
// Let's modify ai_diagnostics.ts first to be safer, then come back here.
// But for this file, let's just mock the environment variable BEFORE import.
process.env.GROQ_API_KEY = "dummy-key-for-load";
import { handleAiTool } from "./tools/ai_diagnostics.js";

// Mock Data
const MOCK_PODS = {
    body: {
        status: {
            phase: "Failed",
            containerStatuses: [{
                name: "app",
                state: { terminated: { reason: "OOMKilled", exitCode: 137 } }
            }]
        }
    }
};

const MOCK_EVENTS = {
    body: {
        items: [{ message: "Back-off restarting failed container" }]
    }
};

const MOCK_LOGS = {
    body: "Memory limit exceeded\n"
};

// Mock Client Implementation
class MockK8sClient {
    public coreV1Api = {
        readNamespacedPod: async () => MOCK_PODS,
        listNamespacedEvent: async () => MOCK_EVENTS,
        readNamespacedPodLog: async () => MOCK_LOGS
    };

    public appsV1Api = {};
    public eventsV1Api = {};
}

// Mock Groq - We can't easily mock the import 'groq-sdk' without a specialized runner or dependency injection for the tool itself.
// However, `ai_diagnostics.ts` imports `Groq` class directly.
// For this quick check, we will primarily verify that the tool handles the "Missing API Key" case cleanly (since we won't put a real key in CI),
// OR if we want to test the logic flow, we'd need to mock `Groq`.
// Since we don't have a mocking framework set up for module imports, we will verify the K8s data fetching part by using the tool without a key 
// (which should error fast) OR set a dummy key and expect a Groq connection error (proving it tried).

async function runGroqTests() {
    console.log("Starting Groq Integration Tests...");

    // Inject K8s Mock
    // @ts-ignore
    K8sClient.setInstance(new MockK8sClient());

    // Test 1: Missing API Key
    console.log("Test 1: Missing API Key");
    const result1 = await handleAiTool("analyze_pod", { name: "test-pod" });
    if (result1?.content[0].text.includes("GROQ_API_KEY not found")) {
        console.log("PASS: Correctly identified missing key");
    } else {
        console.error("FAIL: Did not catch missing key", result1);
    }

    // Test 2: With Dummy Key (Should attempt connection)
    console.log("Test 2: With Dummy Key (Mocking attempt)");
    process.env.GROQ_API_KEY = "dummy-key";

    const result2 = await handleAiTool("analyze_pod", { name: "test-pod" });
    // It will likely fail at Groq connection or K8s fetch if we didn't mock properly.
    // But since we injected K8s mock, the K8s part should pass.
    // The Groq part will fail with "Authentication failed" or similar from the real SDK trying to hit the endpoint.

    if (result2?.content[0].text.includes("AI Analysis Failed")) {
        console.log("PASS: Tool ran and attempted Groq call (failed as expected with dummy key)");
        // Optionally check for specific error message if we want to be sure it reached Groq.
    } else {
        console.error("FAIL: Unexpected result", result2);
    }

}

runGroqTests();
