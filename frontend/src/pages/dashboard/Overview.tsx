import { Link, useOutletContext } from "react-router-dom";
import NemuMascot from "../../components/dashboard/NemuMascot";
import { ArrowUpRight } from "lucide-react";
import type { WorkspaceContext } from "../../components/dashboard/DashboardLayout";


const metrics = [
    {
        label: "Communication score",
        description: "Requires completed communication assessments."
    },
    {
        label: "Learning XP",
        description: "Your coaching rewards."
    },
    {
        label: "Learning streak",
        description: "Your consistent practice history."
    },
    {
        label: "Lessons completed",
        description: "Your completed coaching exercises."
    }
];

export default function Overview() {
    const { user, theme } = useOutletContext<WorkspaceContext>();
    

    return (
        <section className="workspace-page">
            <div className="workspace-panel workspace-hero">
                <div>
                    <div className="workspace-eyebrow">
                        Your communication companion
                    </div>

                    <h1 className="workspace-title">
                        {user?.display_name ? (
                            <>
                                Welcome,
                                <span className="workspace-hero-name">
                                    {user.display_name}.
                                </span>
                            </>
                        ) : (
                            "Welcome to NEMU."
                        )}
                    </h1>

                    <p className="workspace-description">
                        Understand your communication,
                        build confidence and make every word count.
                    </p>

                    <Link
                        className="workspace-action"
                        to="/dashboard/coach"
                    >
                        Explore ToneCoach
                        <ArrowUpRight size={16} />
                    </Link>
                </div>

                <NemuMascot theme={theme} />
            </div>

            <div className="workspace-grid">
                {metrics.map(metric => (
                    <article
                        key={metric.label}
                        className="workspace-panel"
                    >
                        <p>{metric.label}</p>
                        <div className="workspace-metric">—</div>
                        <span className="workspace-status">
                            Data integration pending
                        </span>
                        <p>{metric.description}</p>
                    </article>
                ))}
            </div>

            <div className="workspace-grid">
                <article className="workspace-panel">
                    <h2>Communication insights</h2>
                    <p>
                        Your observed communication patterns
                        will appear here after analysis.
                    </p>
                </article>

                <article className="workspace-panel">
                    <h2>Culture cards</h2>
                    <p>
                        Contextual communication guidance
                        will appear here when available.
                    </p>
                </article>
            </div>
        </section>
    );
}
