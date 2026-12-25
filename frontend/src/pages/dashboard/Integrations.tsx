import {
    Video,
    Mail,
    Bot,
    Puzzle
} from "lucide-react";

const integrations = [
    {
        name: "Google Meet",
        icon: Video,
        description: "Contextual meeting assistance."
    },
    {
        name: "Zoom",
        icon: Video,
        description: "Private communication suggestions."
    },
    {
        name: "Microsoft Teams",
        icon: Video,
        description: "Professional meeting assistance."
    },
    {
        name: "Gmail",
        icon: Mail,
        description: "Email tone checking and send protection."
    },
    {
        name: "Browser extension",
        icon: Puzzle,
        description: "Communication assistance inside your browser."
    },
    {
        name: "NEMU Desktop Mate",
        icon: Bot,
        description: "Your desktop communication companion."
    }
];

export default function Integrations() {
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
                {integrations.map(item => (
                    <article
                        key={item.name}
                        className="workspace-panel"
                    >
                        <item.icon size={28} />
                        <h2>{item.name}</h2>
                        <p>{item.description}</p>
                        <span className="workspace-status">
                            Connection status unavailable
                        </span>
                    </article>
                ))}
            </div>
        </section>
    );
}
