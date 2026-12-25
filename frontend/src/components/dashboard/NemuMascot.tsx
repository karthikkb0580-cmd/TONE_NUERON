import { useEffect, useRef, useState } from "react";

type MascotHandle = {
    smile: () => boolean;
    wave: () => boolean;
    dispose: () => void;
};

type MascotModule = {
    mountDashboardNemu: (
        canvas: HTMLCanvasElement,
        options: {
            getTheme: () => "dark" | "light";
        }
    ) => Promise<MascotHandle>;
};

type Props = {
    theme: "dark" | "light";
};

export default function NemuMascot({ theme }: Props) {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const themeRef = useRef(theme);
    const mascotRef = useRef<MascotHandle | null>(null);

    const [status, setStatus] = useState<
        "loading" | "ready" | "fallback"
    >("loading");

    useEffect(() => {
        themeRef.current = theme;
    }, [theme]);

    useEffect(() => {
        let cancelled = false;
        let instance: MascotHandle | null = null;

        const canvas = canvasRef.current;

        if (!canvas) return;

        async function initialize() {
            try {
                const url = new URL(
                    "/nemu-original/dashboard-mate.mjs",
                    window.location.origin
                ).href;

                const module = await import(
                    /* @vite-ignore */ url
                ) as MascotModule;

                if (cancelled || !canvas) return;

                instance = await module.mountDashboardNemu(
                    canvas,
                    {
                        getTheme: () => themeRef.current
                    }
                );

                if (cancelled) {
                    instance.dispose();
                    return;
                }

                mascotRef.current = instance;
                setStatus("ready");
            } catch (error) {
                if (!cancelled) {
                    console.error(
                        "NEMU renderer unavailable",
                        error
                    );

                    setStatus("fallback");
                }
            }
        }

        void initialize();

        return () => {
            cancelled = true;
            mascotRef.current = null;
            instance?.dispose();
        };
    }, []);

    return (
        <div className="nemu-stage">
            <div className="nemu-stage-light" />
            <div className="nemu-stage-shadow" />

            <canvas
                ref={canvasRef}
                className="nemu-stage-canvas"
                style={{
                    visibility:
                        status === "ready"
                            ? "visible"
                            : "hidden"
                }}
                role="img"
                aria-label="Animated NEMU communication companion"
            />

            {status !== "ready" && (
                <img
                    src="/nemu-original/nemu.png"
                    alt="NEMU communication companion"
                    className="nemu-stage-fallback"
                />
            )}

            {status === "loading" && (
                <span className="nemu-stage-status">
                    NEMU is waking up...
                </span>
            )}

            {status === "fallback" && (
                <span className="nemu-stage-status">
                    Static mascot mode
                </span>
            )}

            <button
                type="button"
                className="nemu-stage-interaction"
                aria-label="Wave to NEMU"
                disabled={status !== "ready"}
                onClick={() => mascotRef.current?.wave()}
            />
        </div>
    );
}
