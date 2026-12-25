import { getApiUrl } from "./runtimeConfig";

async function request<T>(
    path: string,
    payload: Record<string, unknown>
): Promise<T> {
    const configuredUrl = await getApiUrl();

    if (!configuredUrl) {
        throw new Error("Authentication server URL is not configured.");
    }

    const base = new URL(configuredUrl);

    if (!["http:", "https:"].includes(base.protocol)) {
        throw new Error("Invalid authentication server configuration.");
    }

    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 45000);

    try {
        const response = await fetch(
            `${configuredUrl.replace(/\/+$/, "")}/api/v1/auth/${path}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Accept: "application/json"
                },
                body: JSON.stringify(payload),
                signal: controller.signal,
                credentials: "omit",
                cache: "no-store"
            }
        );

        const contentType = response.headers.get("content-type") || "";

        if (!contentType.includes("application/json")) {
            throw new Error(
                `Unexpected authentication server response (HTTP ${response.status}).`
            );
        }

        const data = await response.json();

        if (!response.ok) {
            throw Object.assign(
                new Error("Authentication request failed."),
                {
                    response: {
                        status: response.status,
                        data
                    }
                }
            );
        }

        return data as T;
    } catch (error) {
        if (error instanceof DOMException && error.name === "AbortError") {
            throw new Error("The server took too long to respond. Please try again.");
        }

        if (error instanceof TypeError) {
            throw new Error("Cannot connect to the authentication server.");
        }

        throw error;
    } finally {
        window.clearTimeout(timer);
    }
}

type Session = {
    access_token: string;
    refresh_token: string;
};

type RegistrationGrant = {
    registration_token: string;
    expires_in: number;
};

type RegistrationProfile = {
    email: string;
    registration_token: string;
    full_name: string;
    phone_number: string;
    password: string;
};

function saveSession(data: Session) {
    if (
        typeof data?.access_token !== "string" ||
        typeof data?.refresh_token !== "string" ||
        !data.access_token ||
        !data.refresh_token
    ) {
        throw new Error("The server returned an invalid authentication session.");
    }

    sessionStorage.setItem("access_token", data.access_token);
    sessionStorage.setItem("refresh_token", data.refresh_token);
}

export async function login(email: string, password: string) {
    const data = await request<Session>("login", {
        email: email.trim().toLowerCase(),
        password
    });

    saveSession(data);
    return data;
}

export function startSignup(email: string) {
    return request("signup/start", {
        email: email.trim().toLowerCase()
    });
}

export function resendSignup(email: string) {
    return request("signup/resend", {
        email: email.trim().toLowerCase()
    });
}

export async function verifySignup(email: string, otp: string) {
    const data = await request<RegistrationGrant>("signup/verify", {
        email: email.trim().toLowerCase(),
        otp
    });

    if (
        typeof data?.registration_token !== "string" ||
        !data.registration_token ||
        !Number.isFinite(data.expires_in) ||
        data.expires_in <= 0
    ) {
        throw new Error("Invalid email verification response.");
    }

    return data;
}

export async function completeSignup(profile: RegistrationProfile) {
    const data = await request<Session>("signup/complete", profile);
    saveSession(data);
    return data;
}

export function forgotPassword(email: string) {
    return request("forgot-password", {
        email: email.trim().toLowerCase()
    });
}

export async function resetPassword(
    email: string,
    otp: string,
    newPassword: string
) {
    const result = await request("reset-password", {
        email: email.trim().toLowerCase(),
        otp,
        new_password: newPassword
    });

    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("refresh_token");
    sessionStorage.removeItem("reset_email");

    return result;
}

export function authError(error: unknown): string {
    const err = error as {
        message?: string;
        response?: {
            status?: number;
            data?: { detail?: unknown };
        };
    };

    const status = err?.response?.status;
    const detail = err?.response?.data?.detail;

    switch (status) {
        case 400:
            return typeof detail === "string"
                ? detail
                : "Invalid or expired verification request.";
        case 401:
            return "Incorrect email or password. Please try again.";
        case 403:
            return typeof detail === "string"
                ? detail
                : "Access denied.";
        case 404:
            return "Authentication endpoint unavailable.";
        case 409:
            return "An account already exists. Please sign in.";
        case 422:
            return "Please check the information you entered.";
        case 429:
            return "Too many attempts. Please wait before trying again.";
        case 500:
        case 502:
        case 503:
        case 504:
            return "Authentication service temporarily unavailable.";
        default:
            return err?.message || "Unable to complete authentication.";
    }
}
