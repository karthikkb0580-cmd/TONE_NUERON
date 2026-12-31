import { useCallback, useEffect, useRef, useState } from "react";
import {
    Mail,
    Bot,
    Monitor,
    Mic,
    Camera,
    CheckCircle2,
    XCircle,
    Loader2,
    X,
    ExternalLink
} from "lucide-react";

type PermissionState = "idle" | "requesting" | "granted" | "denied";

type MascotPermissions = {
    screen: PermissionState;
    microphone: PermissionState;
    camera: PermissionState;
};

type DocumentPiPWindow = Window & {
    document: Document;
};

type NavigatorWithPiP = Window & {
    documentPictureInPicture?: {
        requestWindow: (options?: {
            width?: number;
            height?: number;
        }) => Promise<DocumentPiPWindow>;
    };
};

const DESKTOP_BRIDGE_URL = "http://127.0.0.1:47821";

const INITIAL_PERMISSIONS: MascotPermissions = {
    screen: "idle",
    microphone: "idle",
    camera: "idle"
};

const integrations = [
    {
        name: "Gmail",
        icon: Mail,
        description: "Email tone checking and send protection."
    },
    {
        name: "NEMU Desktop Mate",
        icon: Bot,
        description: "Your desktop communication companion."
    }
];

function PermissionIcon({ state }: { state: PermissionState }) {
    if (state === "requesting") {
        return <Loader2 size={14} className="mascot-spin" />;
    }
    if (state === "granted") {
        return <CheckCircle2 size={14} />;
    }
    if (state === "denied") {
        return <XCircle size={14} />;
    }
    return null;
}

export default function Integrations() {
    const [permissions, setPermissions] = useState<MascotPermissions>(
        INITIAL_PERMISSIONS
    );
    const [mascotActive, setMascotActive] = useState(false);
    const [starting, setStarting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [notice, setNotice] = useState<string | null>(null);
    const [pipOpen, setPipOpen] = useState(false);
    const [nativeRunning, setNativeRunning] = useState(false);
    const [bridgeConnected, setBridgeConnected] = useState<boolean | null>(null);

    const streamsRef = useRef<MediaStream[]>([]);
    const pipWindowRef = useRef<DocumentPiPWindow | null>(null);
    const nativeRunningRef = useRef(false);
    const permissionStatusRefs = useRef<globalThis.PermissionStatus[]>([]);
    const stopInFlightRef = useRef(false);

    const checkBridge = useCallback(async () => {
        try {
            const res = await fetch(`${DESKTOP_BRIDGE_URL}/health`);
            if (res.ok) {
                const data = await res.json();
                setBridgeConnected(true);
                if (data?.mascot_running) {
                    nativeRunningRef.current = true;
                    setNativeRunning(true);
                }
                return true;
            }
        } catch {
            // Bridge not running
        }
        setBridgeConnected(false);
        return false;
    }, []);

    useEffect(() => {
        checkBridge();
    }, [checkBridge]);

    const clearPermissionListeners = useCallback(() => {
        for (const status of permissionStatusRefs.current) {
            status.onchange = null;
        }
        permissionStatusRefs.current = [];
    }, []);

    const stopAllStreams = useCallback(() => {
        for (const stream of streamsRef.current) {
            for (const track of stream.getTracks()) {
                track.onended = null;
                track.stop();
            }
        }
        streamsRef.current = [];
    }, []);

    const sendStopToBridge = useCallback((useBeacon = false) => {
        const url = `${DESKTOP_BRIDGE_URL}/stop`;
        if (useBeacon && typeof navigator.sendBeacon === "function") {
            const blob = new Blob(["{}"], { type: "application/json" });
            navigator.sendBeacon(url, blob);
            return;
        }
        fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: "{}"
        }).catch(() => {});
    }, []);

    const stopMascot = useCallback((reason?: string) => {
        if (stopInFlightRef.current) return;
        stopInFlightRef.current = true;

        clearPermissionListeners();
        stopAllStreams();

        if (pipWindowRef.current && !pipWindowRef.current.closed) {
            pipWindowRef.current.close();
        }
        pipWindowRef.current = null;

        if (nativeRunningRef.current) {
            sendStopToBridge(false);
        }

        nativeRunningRef.current = false;
        setNativeRunning(false);
        setPipOpen(false);
        setMascotActive(false);
        setStarting(false);
        setPermissions(INITIAL_PERMISSIONS);
        setError(reason ?? null);
        setNotice(null);

        stopInFlightRef.current = false;
    }, [clearPermissionListeners, sendStopToBridge, stopAllStreams]);

    useEffect(() => {
        const handlePageHide = () => {
            if (nativeRunningRef.current) {
                sendStopToBridge(true);
            }
        };

        window.addEventListener("pagehide", handlePageHide);

        return () => {
            window.removeEventListener("pagehide", handlePageHide);
            clearPermissionListeners();
            stopAllStreams();
            if (nativeRunningRef.current) {
                sendStopToBridge(false);
                nativeRunningRef.current = false;
            }
            if (pipWindowRef.current && !pipWindowRef.current.closed) {
                pipWindowRef.current.close();
            }
        };
    }, [clearPermissionListeners, sendStopToBridge, stopAllStreams]);

    const openFloatingWindow = useCallback(async () => {
        const pip = (window as NavigatorWithPiP).documentPictureInPicture;
        if (!pip) return false;

        try {
            const win = await pip.requestWindow({
                width: 280,
                height: 300
            });

            pipWindowRef.current = win;
            win.document.title = "NEMU Desktop Mascot";
            win.document.body.style.margin = "0";
            win.document.body.style.overflow = "hidden";
            win.document.body.style.background = "#131314";

            const frame = win.document.createElement("iframe");
            frame.src = "/nemu-original/desktop.html";
            frame.title = "NEMU Desktop Mascot";
            frame.style.border = "0";
            frame.style.width = "100%";
            frame.style.height = "100%";
            frame.style.background = "transparent";
            win.document.body.appendChild(frame);

            win.addEventListener("pagehide", () => {
                pipWindowRef.current = null;
                setPipOpen(false);
            });

            setPipOpen(true);
            return true;
        } catch {
            return false;
        }
    }, []);

    const handleStartMascot = async () => {
        if (starting) return;

        setError(null);
        setNotice(null);
        setStarting(true);
        stopAllStreams();

        if (
            !navigator.mediaDevices ||
            typeof navigator.mediaDevices.getDisplayMedia !== "function" ||
            typeof navigator.mediaDevices.getUserMedia !== "function"
        ) {
            setStarting(false);
            setError(
                "Screen capture, microphone, and camera APIs require a modern browser on HTTPS or localhost."
            );
            return;
        }

        const collected: MediaStream[] = [];

        try {
            // 1. Screen capture permission
            setPermissions({
                screen: "requesting",
                microphone: "idle",
                camera: "idle"
            });

            const screenStream =
                await navigator.mediaDevices.getDisplayMedia({
                    video: true,
                    audio: false
                });

            collected.push(screenStream);
            setPermissions(prev => ({ ...prev, screen: "granted" }));

            // Stop mascot automatically if screen capture is stopped/revoked
            screenStream.getTracks().forEach(track => {
                track.onended = () => {
                    stopMascot(
                        "Screen capture permission was removed — desktop mascot stopped automatically."
                    );
                };
            });
        } catch {
            setPermissions(prev => ({ ...prev, screen: "denied" }));
            setStarting(false);
            setError(
                "Screen capture permission was denied. Please allow all 3 permissions to start the desktop mascot."
            );
            return;
        }

        try {
            // 2. Microphone permission
            setPermissions(prev => ({ ...prev, microphone: "requesting" }));

            const micStream = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            collected.push(micStream);
            setPermissions(prev => ({ ...prev, microphone: "granted" }));

            // Stop mascot automatically if microphone is disconnected/revoked
            micStream.getTracks().forEach(track => {
                track.onended = () => {
                    stopMascot(
                        "Microphone permission was removed — desktop mascot stopped automatically."
                    );
                };
            });
        } catch {
            collected.forEach(s => s.getTracks().forEach(t => t.stop()));
            setPermissions(prev => ({ ...prev, microphone: "denied" }));
            setStarting(false);
            setError(
                "Microphone permission was denied. Please allow all 3 permissions to start the desktop mascot."
            );
            return;
        }

        try {
            // 3. Camera permission
            setPermissions(prev => ({ ...prev, camera: "requesting" }));

            const camStream = await navigator.mediaDevices.getUserMedia({
                video: true
            });

            collected.push(camStream);
            setPermissions(prev => ({ ...prev, camera: "granted" }));

            // Stop mascot automatically if camera is disconnected/revoked
            camStream.getTracks().forEach(track => {
                track.onended = () => {
                    stopMascot(
                        "Camera permission was removed — desktop mascot stopped automatically."
                    );
                };
            });
        } catch {
            collected.forEach(s => s.getTracks().forEach(t => t.stop()));
            setPermissions(prev => ({ ...prev, camera: "denied" }));
            setStarting(false);
            setError(
                "Camera permission was denied. Please allow all 3 permissions to start the desktop mascot."
            );
            return;
        }

        streamsRef.current = collected;

        // Also watch browser Permission API for live revocation of microphone/camera
        if (navigator.permissions?.query) {
            for (const name of ["microphone", "camera"] as const) {
                try {
                    const status = await navigator.permissions.query({
                        name: name as PermissionName
                    });
                    status.onchange = () => {
                        if (status.state !== "granted") {
                            const label =
                                name === "microphone"
                                    ? "Microphone"
                                    : "Camera";
                            stopMascot(
                                `${label} permission was revoked — desktop mascot stopped automatically.`
                            );
                        }
                    };
                    permissionStatusRefs.current.push(status);
                } catch {
                    // Browser does not support querying this permission name
                }
            }
        }

        setMascotActive(true);
        setStarting(false);

        // Try launching the native Windows desktop mascot bridge:
        // runs the local Python mascot command and minimizes the browser.
        try {
            const response = await fetch(`${DESKTOP_BRIDGE_URL}/start`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    permissions: {
                        screen: true,
                        microphone: true,
                        camera: true
                    },
                    minimize_browser: true
                })
            });

            if (response.ok) {
                const payload = await response.json();
                const monitorCount = Array.isArray(payload?.monitors)
                    ? payload.monitors.length
                    : 0;
                const screenNote =
                    monitorCount > 1
                        ? `across all ${monitorCount} screens`
                        : "across your desktop";

                nativeRunningRef.current = true;
                setBridgeConnected(true);
                setNativeRunning(true);
                setNotice(
                    `NEMU Desktop Mascot launched ${screenNote}. Drag and drop it freely anywhere outside the browser. Removing any permission stops it automatically.`
                );
                return;
            }
        } catch {
            setBridgeConnected(false);
        }

        // Do not auto-open a browser Picture-in-Picture window:
        // tell the user clearly that the native Windows bridge is required.
        setNotice(
            "All 3 permissions granted. The native desktop bridge is not running yet, so NEMU cannot come outside the browser. Run .\\start-desktop-bridge.ps1 in PowerShell from e:\\TONE_NUERON, then click Start Desktop Mascot again."
        );
    };

    const allGranted =
        permissions.screen === "granted" &&
        permissions.microphone === "granted" &&
        permissions.camera === "granted";

    return (
        <section className="workspace-page">
            <div className="workspace-eyebrow">
                Connected workspace
            </div>

            <h1 className="workspace-title">
                Wherever you communicate.
            </h1>

            <p className="workspace-description">
                Manage your meeting assistants and communication
                plugins from one place.
            </p>

            <div className="workspace-grid">
                {integrations.map(item => {
                    const isDesktopMate =
                        item.name === "NEMU Desktop Mate";

                    return (
                        <article
                            key={item.name}
                            className="workspace-panel"
                        >
                            <item.icon size={28} />
                            <h2>{item.name}</h2>
                            <p>{item.description}</p>

                            {isDesktopMate ? (
                                <div className="mascot-control-group">
                                    <span className="workspace-status">
                                        {nativeRunning
                                            ? "Active outside browser — native desktop mascot"
                                            : bridgeConnected
                                            ? "Desktop bridge connected — ready to launch"
                                            : bridgeConnected === false
                                            ? "Desktop bridge offline — run .\\start-desktop-bridge.ps1"
                                            : "Checking desktop bridge..."}
                                    </span>

                                    <div className="mascot-permissions">
                                        <span
                                            className={`mascot-permission-pill is-${permissions.screen}`}
                                        >
                                            <Monitor size={13} />
                                            Screen capture
                                            <PermissionIcon
                                                state={permissions.screen}
                                            />
                                        </span>

                                        <span
                                            className={`mascot-permission-pill is-${permissions.microphone}`}
                                        >
                                            <Mic size={13} />
                                            Microphone
                                            <PermissionIcon
                                                state={permissions.microphone}
                                            />
                                        </span>

                                        <span
                                            className={`mascot-permission-pill is-${permissions.camera}`}
                                        >
                                            <Camera size={13} />
                                            Camera
                                            <PermissionIcon
                                                state={permissions.camera}
                                            />
                                        </span>
                                    </div>

                                    {error && (
                                        <p className="mascot-feedback is-error">
                                            {error}
                                        </p>
                                    )}

                                    {notice && allGranted && (
                                        <p className="mascot-feedback">
                                            {notice}
                                        </p>
                                    )}

                                    <div className="mascot-actions">
                                        {!mascotActive ? (
                                            <button
                                                type="button"
                                                className="workspace-action"
                                                onClick={handleStartMascot}
                                                disabled={starting}
                                            >
                                                <Bot size={16} />
                                                {starting
                                                    ? "Requesting permissions..."
                                                    : "Start Desktop Mascot"}
                                            </button>
                                        ) : (
                                            <>
                                                <button
                                                    type="button"
                                                    className="workspace-action"
                                                    onClick={() => stopMascot()}
                                                >
                                                    <X size={16} />
                                                    Stop Desktop Mascot
                                                </button>

                                                {!pipOpen && (
                                                    <button
                                                        type="button"
                                                        className="workspace-icon"
                                                        title="Pop out floating mascot window"
                                                        aria-label="Pop out floating mascot window"
                                                        onClick={
                                                            openFloatingWindow
                                                        }
                                                    >
                                                        <ExternalLink
                                                            size={18}
                                                        />
                                                    </button>
                                                )}
                                            </>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <span className="workspace-status">
                                    Connection status unavailable
                                </span>
                            )}
                        </article>
                    );
                })}
            </div>

            {mascotActive && !nativeRunning && (
                <div
                    className="nemu-desktop-dock"
                    role="complementary"
                    aria-label="NEMU Desktop Mascot"
                >
                    <button
                        type="button"
                        className="nemu-desktop-dock-close"
                        aria-label="Close desktop mascot"
                        onClick={() => stopMascot()}
                    >
                        <X size={14} />
                    </button>

                    <iframe
                        src="/nemu-original/desktop.html"
                        title="NEMU Desktop Mascot"
                        className="nemu-desktop-dock-frame"
                        allow="autoplay"
                    />
                </div>
            )}
        </section>
    );
}
