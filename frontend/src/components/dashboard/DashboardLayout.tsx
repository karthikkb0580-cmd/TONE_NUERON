import { useEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";
import {
    NavLink,
    Outlet,
    useLocation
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

export default function DashboardLayout() {
    const location = useLocation();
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

    const toggleTheme = () => {
        setTheme(value =>
            value === "dark" ? "light" : "dark"
        );
    };

    const context: WorkspaceContext = {
        user,
        identityError,
        theme,
        toggleTheme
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
                    }`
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
                            onClick={() => setMenuOpen(false)}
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
                    

                    

                    <div className="workspace-account">
                        <UserRound size={20} />

                        <div>
                            <strong>
                                {user?.display_name || "My account"}
                            </strong>
                            <small>
                                {user?.email ||
                                    (identityError
                                        ? "Identity unavailable"
                                        : "Loading account")}
                            </small>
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

                    <button
                        className="workspace-icon"
                        aria-label={
                            theme === "dark"
                                ? "Switch to light theme"
                                : "Switch to dark theme"
                        }
                        onClick={toggleTheme}
                    >
                        {theme === "dark"
                            ? <Sun size={20} />
                            : <Moon size={20} />}
                    </button>
                </header>

                <AnimatePresence mode="wait">
                    <motion.div
                        key={location.pathname}
                        initial={{
                            opacity: 0,
                            y: reducedMotion ? 0 : 12
                        }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{
                            opacity: 0,
                            y: reducedMotion ? 0 : -8
                        }}
                        transition={{
                            duration: reducedMotion
                                ? 0
                                : dashboardConfig.transitionDuration
                        }}
                    >
                        <Outlet context={context} />
                    </motion.div>
                </AnimatePresence>
            </main>
        </div>
    );
}

