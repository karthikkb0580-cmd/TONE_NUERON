type RuntimeConfig = {
    apiBaseUrl: string;
};

let pendingConfig: Promise<string> | undefined;

async function loadApiUrl(): Promise<string> {
    const response = await fetch(
        "/nemu-original/runtime-config.json",
        {
            cache: "no-store",
            signal: AbortSignal.timeout(10000)
        }
    );

    if (!response.ok) {
        throw new Error("Unable to load API configuration.");
    }

    const config: RuntimeConfig = await response.json();

    if (typeof config.apiBaseUrl !== "string") {
        throw new Error("API URL is missing.");
    }

    const url = new URL(config.apiBaseUrl);

    if (
        !["https:", "http:"].includes(url.protocol) ||
        url.username ||
        url.password ||
        url.search ||
        url.hash
    ) {
        throw new Error("Invalid API configuration.");
    }

    return url.href.replace(/\/+$/, "");
}

export function getApiUrl(): Promise<string> {
    if (!pendingConfig) {
        pendingConfig = loadApiUrl().catch(error => {
            pendingConfig = undefined;
            throw error;
        });
    }

    return pendingConfig;
}
