import { useOutletContext } from "react-router-dom";
import {
    UserRound,
    Palette,
    ShieldCheck,
    Bell,
    LockKeyhole,
    Languages
} from "lucide-react";
import type { WorkspaceContext } from "../../components/dashboard/DashboardLayout";

export default function Settings() {
    const {
        user,
        identityError,
        theme,
        toggleTheme
    } = useOutletContext<WorkspaceContext>();

    return (
        <section className="workspace-page">
            <div className="workspace-eyebrow">
                Make NEMU yours
            </div>

            <h1 className="workspace-title">
                Your preferences.
            </h1>

            <p className="workspace-description">
                Control your account, appearance and privacy.
            </p>

            <div className="workspace-grid">
                <article className="workspace-panel">
                    <UserRound size={28} />
                    <h2>Personal profile</h2>
                    <p>
                        {user?.email ||
                            (identityError
                                ? "Unable to load account."
                                : "Loading account...")}
                    </p>
                </article>

                <article className="workspace-panel">
                    <Palette size={28} />
                    <h2>Appearance</h2>
                    <p>Current theme: {theme}</p>

                    <button
                        className="workspace-action"
                        onClick={toggleTheme}
                    >
                        Switch to {theme === "dark"
                            ? "light"
                            : "dark"} theme
                    </button>
                </article>

                <article className="workspace-panel">
                    <Languages size={28} />
                    <h2>Communication preferences</h2>
                    <p>Language and coaching preferences.</p>
                    <span className="workspace-status">
                        Integration pending
                    </span>
                </article>

                <article className="workspace-panel">
                    <Bell size={28} />
                    <h2>Notifications and NEMU</h2>
                    <p>Mascot behaviour and private alerts.</p>
                    <span className="workspace-status">
                        Integration pending
                    </span>
                </article>

                <article className="workspace-panel">
                    <LockKeyhole size={28} />
                    <h2>Account security</h2>
                    <p>Password and active session management.</p>
                    <span className="workspace-status">
                        Integration pending
                    </span>
                </article>

                <article className="workspace-panel">
                    <ShieldCheck size={28} />
                    <h2>Privacy and data</h2>
                    <p>Consent, retention, export and deletion.</p>
                    <span className="workspace-status">
                        Integration pending
                    </span>
                </article>
            </div>
        </section>
    );
}
