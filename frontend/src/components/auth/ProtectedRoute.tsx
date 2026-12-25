import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import api from "../../services/api";

type AuthState =
    | "checking"
    | "authenticated"
    | "unauthorized"
    | "unavailable";

export default function ProtectedRoute({
    children
}: {
    children: ReactNode;
}) {
    const [state, setState] = useState<AuthState>("checking");
    const [attempt, setAttempt] = useState(0);

    useEffect(() => {
        const controller = new AbortController();

        async function validateSession() {
            const token = sessionStorage.getItem("access_token");

            if (!token) {
                setState("unauthorized");
                return;
            }

            try {
                const response = await api.get("/api/v1/auth/me", {
                    signal: controller.signal
                });

                if (controller.signal.aborted) return;

                const user = response.data;

                if (
                    !user ||
                    typeof user !== "object" ||
                    typeof user.email !== "string" ||
                    typeof user.id !== "string"
                ) {
                    throw new Error("Invalid session response.");
                }

                setState("authenticated");
            } catch (error: unknown) {
                if (controller.signal.aborted) return;

                const failure = error as {
                    response?: { status?: number };
                };

                const status = failure.response?.status;

                if (status === 401 || status === 403) {
                    sessionStorage.removeItem("access_token");
                    sessionStorage.removeItem("refresh_token");

                    setState("unauthorized");
                } else {
                    setState("unavailable");
                }
            }
        }

        void validateSession();

        return () => controller.abort();
    }, [attempt]);

    useEffect(() => {
        if (state === "unauthorized") {
            window.location.replace(
                "/nemu-original/index.html?auth=signin"
            );
        }
    }, [state]);

    if (state === "authenticated") {
        return <>{children}</>;
    }

    return (
        <main className="min-h-screen grid place-items-center bg-[#131314] text-white">
            <div className="text-center p-8" role="status">
                <h1 className="text-2xl font-semibold">
                    Tone Neuron
                </h1>

                <p className="mt-4 text-gray-300">
                    {state === "unavailable"
                        ? "Unable to verify your session. Please try again."
                        : state === "unauthorized"
                            ? "Returning to sign in..."
                            : "Opening your workspace..."}
                </p>

                {state === "unavailable" && (
                    <button
                        className="mt-5 px-5 py-3 rounded-xl bg-orange-300 text-black"
                        onClick={() => {
                            setState("checking");
                            setAttempt(value => value + 1);
                        }}
                    >
                        Retry
                    </button>
                )}
            </div>
        </main>
    );
}
