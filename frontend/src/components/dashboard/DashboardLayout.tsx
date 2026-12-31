import { useEffect, useRef, useState } from "react";
import type { CSSProperties, MouseEvent as ReactMouseEvent } from "react";
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";
import {
    NavLink,
    Outlet,
    useLocation,
    useNavigate
} from "react-router-dom";
import {
    Sun,
    Moon,
    Menu,
    X,
    UserRound
} from "lucide-react";
import {
    AnimatePresence,
    motion,
    useReducedMotion
} from "framer-motion";
import api from "../../services/api";
import {
    dashboardNavigation,
    dashboardConfig
} from "../../config/dashboard/workspace";
import { useThemeStore } from "../../store/themeStore";
import "./workspace.css";
import "./ambient-workspace.css";
import "./workspace-refinement.css";

export type WorkspaceUser = {
    id: string;
    email: string;
    username?: string;
    display_name?: string | null;
};

export type WorkspaceContext = {
    user: WorkspaceUser | null;
    identityError: boolean;
    theme: "dark" | "light";
    toggleTheme: () => void;
};

type InkWave = {
    id: number;
    color: "dark" | "light";
    x: number;
    y: number;
    size: number;
};

// Single sleek irregular organic ink shape centered at (0, 0)
const INK_BLOB_PATH =
    "M2,-84 C20,-86 30,-66 44,-58 C60,-50 76,-58 82,-40 C88,-24 68,-12 76,6 C86,26 80,46 60,52 C44,58 38,76 20,82 C2,88 -12,70 -30,74 C-50,78 -68,66 -72,46 C-76,28 -62,16 -74,0 C-88,-18 -82,-40 -64,-52 C-48,-62 -40,-76 -22,-80 C-10,-82 -6,-82 2,-84 Z";

export default function DashboardLayout() {
    const location = useLocation();
    const navigate = useNavigate();
    const reducedMotion = useReducedMotion();
    const root = useRef<HTMLDivElement>(null);

    const [theme, setTheme] = useState<"dark" | "light">(
        () => localStorage.getItem("tone-theme") === "dark"
            ? "dark"
            : "light"
    );

    const [user, setUser] =
        useState<WorkspaceUser | null>(null);

    const [identityError, setIdentityError] =
        useState(false);

    const [menuOpen, setMenuOpen] = useState(false);

    const [sidebarCollapsed, setSidebarCollapsed] = useState(
        () => localStorage.getItem("nemu-sidebar-collapsed") === "true"
    );

    const [inkWave, setInkWave] = useState<InkWave | null>(null);
    const [topbarHidden, setTopbarHidden] = useState(false);

    const inkTimersRef = useRef<number[]>([]);

    useEffect(() => {
        localStorage.setItem(
            "nemu-sidebar-collapsed",
            String(sidebarCollapsed)
        );
    }, [sidebarCollapsed]);

    useEffect(() => {
        localStorage.setItem("tone-theme", theme);
        useThemeStore.getState().setTheme(theme);
    }, [theme]);

    useEffect(() => {
        const controller = new AbortController();

        Promise.all([
            api.get(dashboardConfig.identityEndpoint, {
                signal: controller.signal
            }),
            api.get("/api/v1/profile", {
                signal: controller.signal
            })
        ]).then(([response, profileResponse]) => {
            if (controller.signal.aborted) return;

            const data = response.data;

            if (
                typeof data?.id !== "string" ||
                typeof data?.email !== "string"
            ) {
                throw new Error("Invalid identity");
            }

            const displayName = profileResponse.data?.display_name;

            setUser({
                ...data,
                display_name:
                    typeof displayName === "string"
                        ? displayName.trim() || null
                        : null
            });
        }).catch(() => {
            if (!controller.signal.aborted) {
                setIdentityError(true);
            }
        });

        return () => controller.abort();
    }, []);

    useEffect(() => {
        const element = root.current;

        if (!element || reducedMotion) return;

        function move(event: PointerEvent) {
            element?.style.setProperty(
                "--cursor-x",
                `${event.clientX}px`
            );

            element?.style.setProperty(
                "--cursor-y",
                `${event.clientY}px`
            );
        }

        window.addEventListener("pointermove", move);

        return () => {
            window.removeEventListener("pointermove", move);
        };
    }, [reducedMotion]);

    useEffect(() => {
        const handleScroll = () => {
            setTopbarHidden(window.scrollY > 90);
        };

        handleScroll();
        window.addEventListener("scroll", handleScroll, { passive: true });

        return () => {
            window.removeEventListener("scroll", handleScroll);
        };
    }, []);

    useEffect(() => {
        return () => {
            inkTimersRef.current.forEach(id => window.clearTimeout(id));
            inkTimersRef.current = [];
        };
    }, []);

    const triggerInkTransition = (
        x: number,
        y: number,
        color: "dark" | "light",
        onCover: () => void
    ) => {
        if (reducedMotion) {
            onCover();
            return;
        }

        const maxX = Math.max(x, window.innerWidth - x);
        const maxY = Math.max(y, window.innerHeight - y);
        const radius = Math.hypot(maxX, maxY);
        // Scale SVG viewBox (inner radius ~68 out of 120 half-size) so irregular ink fully covers every corner
        const size = radius * 3.8;

        inkTimersRef.current.forEach(id => window.clearTimeout(id));
        inkTimersRef.current = [];

        setInkWave({
            id: Date.now(),
            color,
            x,
            y,
            size
        });

        // Swap theme or navigate smoothly right as the ink covers the screen
        const swapTimer = window.setTimeout(() => {
            onCover();
        }, 420);

        const endTimer = window.setTimeout(() => {
            setInkWave(null);
        }, 980);

        inkTimersRef.current = [swapTimer, endTimer];
    };

    const toggleTheme = (event?: ReactMouseEvent<HTMLButtonElement>) => {
        const nextTheme: "dark" | "light" =
            theme === "dark" ? "light" : "dark";

        const rect = event?.currentTarget?.getBoundingClientRect();
        const x = rect ? rect.left + rect.width / 2 : window.innerWidth - 48;
        const y = rect ? rect.top + rect.height / 2 : 48;

        triggerInkTransition(x, y, nextTheme, () => {
            setTheme(nextTheme);
        });
    };

    const handleNavClick = (
        event: ReactMouseEvent<HTMLAnchorElement>,
        path: string
    ) => {
        setMenuOpen(false);

        if (location.pathname === path || reducedMotion) {
            return;
        }

        event.preventDefault();
        const rect = event.currentTarget.getBoundingClientRect();
        const x = event.clientX || rect.left + rect.width / 2;
        const y = event.clientY || rect.top + rect.height / 2;

        triggerInkTransition(x, y, theme, () => {
            navigate(path);
        });
    };

    const context: WorkspaceContext = {
        user,
        identityError,
        theme,
        toggleTheme: () => toggleTheme()
    };

    return (
        <div
            ref={root}
            className={`nemu-workspace ${
                sidebarCollapsed ? "sidebar-collapsed" : ""
            }`}
            data-theme={theme}
            style={{
                "--transition-duration":
                    `${dashboardConfig.transitionDuration}s`
            } as CSSProperties}
        >
            <div className="workspace-ambient" />
            <div className="workspace-cursor" />

            <AnimatePresence>
                {inkWave && (
                    <motion.div
                        key={inkWave.id}
                        className={`venom-ink-overlay is-${inkWave.color}`}
                        aria-hidden="true"
                        initial={{ opacity: 0.98 }}
                        animate={{ opacity: [0.98, 1, 1, 0] }}
                        exit={{ opacity: 0 }}
                        transition={{
                            duration: 0.94,
                            times: [0, 0.36, 0.54, 1],
                            ease: [0.4, 0, 0.2, 1]
                        }}
                    >
                        <motion.svg
                            className="venom-ink-blob"
                            viewBox="-120 -120 240 240"
                            style={{
                                width: inkWave.size,
                                height: inkWave.size,
                                left: inkWave.x - inkWave.size / 2,
                                top: inkWave.y - inkWave.size / 2
                            }}
                            initial={{ scale: 0.01, rotate: -10 }}
                            animate={{
                                scale: [0.01, 0.62, 1.16, 1.2],
                                rotate: [-10, 2, 7, 10]
                            }}
                            transition={{
                                duration: 0.92,
                                times: [0, 0.3, 0.52, 1],
                                ease: [0.22, 1, 0.36, 1]
                            }}
                        >
                            <defs>
                                <filter
                                    id={`ink-distort-${inkWave.id}`}
                                    x="-30%"
                                    y="-30%"
                                    width="160%"
                                    height="160%"
                                >
                                    <feTurbulence
                                        type="fractalNoise"
                                        baseFrequency="0.024"
                                        numOctaves="2"
                                        seed={inkWave.id % 97}
                                        result="noise"
                                    />
                                    <feDisplacementMap
                                        in="SourceGraphic"
                                        in2="noise"
                                        scale="13"
                                        xChannelSelector="R"
                                        yChannelSelector="G"
                                    />
                                </filter>
                            </defs>
                            <g filter={`url(#ink-distort-${inkWave.id})`}>
                                <path d={INK_BLOB_PATH} className="venom-ink-fill" />
                            </g>
                        </motion.svg>
                    </motion.div>
                )}
            </AnimatePresence>

            {menuOpen && (
                <button
                    className="workspace-overlay"
                    aria-label="Close navigation"
                    onClick={() => setMenuOpen(false)}
                />
            )}

            <aside
                className={
                    `workspace-sidebar ${
                        menuOpen ? "is-open" : ""
                    } ${topbarHidden ? "is-hidden" : ""}`
                }
            >
                <div className="workspace-brand">
                    <button
                        type="button"
                        className="workspace-collapse"
                        aria-label={
                            sidebarCollapsed
                                ? "Expand sidebar"
                                : "Collapse sidebar"
                        }
                        aria-expanded={!sidebarCollapsed}
                        aria-controls="workspace-navigation"
                        title={
                            sidebarCollapsed
                                ? "Expand sidebar"
                                : "Collapse sidebar"
                        }
                        onClick={() =>
                            setSidebarCollapsed(value => !value)
                        }
                    >
                        {sidebarCollapsed
                            ? <PanelLeftOpen size={20} />
                            : <PanelLeftClose size={20} />}
                    </button>
                    

                    <div>
                        <strong>NEMU</strong>
                        <small>TONE NEURON</small>
                    </div>

                    <button
                        className="workspace-icon mobile-close"
                        aria-label="Close menu"
                        onClick={() => setMenuOpen(false)}
                    >
                        <X size={20} />
                    </button>
                </div>

                <nav id="workspace-navigation" aria-label="Dashboard navigation">
                    {dashboardNavigation.map(item => (
                        <NavLink
                            key={item.path}
                            title={item.label}
                            aria-label={item.label}
                            to={item.path}
                            end={item.end}
                            onClick={event => handleNavClick(event, item.path)}
                            className={({ isActive }) =>
                                `workspace-nav ${
                                    isActive ? "active" : ""
                                }`
                            }
                        >
                            <item.icon size={19} />
                            <span>{item.label}</span>
                        </NavLink>
                    ))}
                </nav>

                <div className="workspace-sidebar-footer">
                    <button
                        type="button"
                        className="workspace-icon workspace-theme-btn"
                        aria-label={
                            theme === "dark"
                                ? "Switch to light theme"
                                : "Switch to dark theme"
                        }
                        title={
                            theme === "dark"
                                ? "Switch to light theme"
                                : "Switch to dark theme"
                        }
                        onClick={event => toggleTheme(event)}
                    >
                        {theme === "dark"
                            ? <Sun size={18} />
                            : <Moon size={18} />}
                    </button>

                    <div className="workspace-account">
                        <UserRound size={18} />

                        <div>
                            <strong>
                                {user?.display_name || "My account"}
                            </strong>
                        </div>
                    </div>
                </div>
            </aside>

            <main className="workspace-main">
                <header className="workspace-header">
                    <button
                        className="workspace-icon mobile-menu"
                        aria-label="Open navigation"
                        onClick={() => setMenuOpen(true)}
                    >
                        <Menu size={22} />
                    </button>

                    <div className="workspace-header-label">
                        YOUR PERSONAL WORKSPACE
                    </div>
                </header>

                <AnimatePresence mode="wait">
                    <motion.div
                        className="workspace-page-transition"
                        key={location.pathname}
                        initial={{
                            opacity: 0,
                            y: reducedMotion ? 0 : 10
                        }}
                        animate={{
                            opacity: 1,
                            y: 0
                        }}
                        exit={{
                            opacity: 0,
                            y: reducedMotion ? 0 : -6
                        }}
                        transition={{
                            duration: reducedMotion ? 0 : 0.32,
                            ease: [0.4, 0, 0.2, 1]
                        }}
                    >
                        <Outlet context={context} />
                    </motion.div>
                </AnimatePresence>
            </main>
        </div>
    );
}

