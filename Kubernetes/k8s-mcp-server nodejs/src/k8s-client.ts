import { KubeConfig, CoreV1Api, AppsV1Api, EventsV1Api, Log } from '@kubernetes/client-node';

/**
 * Singleton Kubernetes Client Wrapper
 * Handles configuration loading (In-Cluster > Kubeconfig) and API client instantiation.
 */
export class K8sClient {
    private static instance: K8sClient;
    private kc: KubeConfig;

    public coreV1Api: CoreV1Api;
    public appsV1Api: AppsV1Api;
    public eventsV1Api: EventsV1Api;

    private constructor() {
        this.kc = new KubeConfig();
        try {
            this.kc.loadFromDefault();
        } catch (e) {
            console.error("Failed to load Kubernetes configuration. Ensure ~/.kube/config exists or running in-cluster.", e);
            throw e;
        }

        this.coreV1Api = this.kc.makeApiClient(CoreV1Api);
        this.appsV1Api = this.kc.makeApiClient(AppsV1Api);
        this.eventsV1Api = this.kc.makeApiClient(EventsV1Api);
    }

    public static getInstance(): K8sClient {
        if (!K8sClient.instance) {
            K8sClient.instance = new K8sClient();
        }
        return K8sClient.instance;
    }

    // Allow injection for testing
    public static setInstance(mock: K8sClient): void {
        K8sClient.instance = mock;
    }

    public getKubeConfig(): KubeConfig {
        return this.kc;
    }
}

// Helper for creating lazy proxies that delegate to the current instance
const createProxy = <T extends object>(getter: () => T): T => {
    return new Proxy({} as T, {
        get: (_, prop) => {
            const instance = getter();
            const value = (instance as any)[prop];
            return typeof value === 'function' ? value.bind(instance) : value;
        }
    });
};

// Export proxies that always resolve to the current singleton instance (real or mock)
export const k8sClient = new Proxy({}, {
    get: (_, prop) => (K8sClient.getInstance() as any)[prop]
}) as K8sClient;

export const coreV1Api = createProxy(() => K8sClient.getInstance().coreV1Api);
export const appsV1Api = createProxy(() => K8sClient.getInstance().appsV1Api);
export const eventsV1Api = createProxy(() => K8sClient.getInstance().eventsV1Api);
