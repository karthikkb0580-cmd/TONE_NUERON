import {
    GraduationCap,
    Brain,
    Trophy,
    Target
} from "lucide-react";

const modes = [
    {
        title: "Normal coaching",
        icon: GraduationCap,
        description:
            "Build communication skills through structured lessons, scenarios and quizzes."
    },
    {
        title: "Personalized coaching",
        icon: Brain,
        description:
            "Practice using your own communication patterns and improvement areas."
    }
];

export default function ToneCoach() {
    return (
        <section className="workspace-page">
            <div className="workspace-eyebrow">
                Learn with NEMU
            </div>

            <h1 className="workspace-title">
                Confidence is a skill.
            </h1>

            <p className="workspace-description">
                Practice better conversations, one lesson at a time.
            </p>

            <div className="workspace-grid">
                {modes.map(mode => (
                    <article
                        key={mode.title}
                        className="workspace-panel"
                    >
                        <mode.icon size={32} />
                        <h2>{mode.title}</h2>
                        <p>{mode.description}</p>
                        <button
                            className="workspace-action"
                            disabled
                        >
                            Lesson integration pending
                        </button>
                    </article>
                ))}

                <article className="workspace-panel">
                    <Trophy size={28} />
                    <h2>Achievements</h2>
                    <p>Learning rewards and mastery progress.</p>
                </article>

                <article className="workspace-panel">
                    <Target size={28} />
                    <h2>Weekly goals</h2>
                    <p>Your personal learning targets.</p>
                </article>
            </div>
        </section>
    );
}
