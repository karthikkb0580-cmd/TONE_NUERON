export type NemuDisplay =
    | "idle"
    | "listening"
    | "email"
    | "coaching"

export interface LandingScene {
    id: string
    eyebrow: string
    title: string
    description: string
    display: NemuDisplay
    alignment: "left" | "right"
}

export const landingScenes: LandingScene[] = [
    {
        id: "hero",
        eyebrow: "MEET NEMU",
        title: "Praise or sarcasm?",
        description: "Understand what people mean, not just what they say. Meet your AI communication companion.",
        display: "idle",
        alignment: "left"
    },
    {
        id: "meetings",
        eyebrow: "REAL-TIME COMMUNICATION",
        title: "Read between the lines.",
        description: "Get subtle communication guidance during video calls without interrupting the conversation.",
        display: "listening",
        alignment: "right"
    },
    {
        id: "sales",
        eyebrow: "SMARTER FOLLOW-UPS",
        title: "Make every word count.",
        description: "Turn uncertain sales follow-ups into clear, confident and professional conversations.",
        display: "email",
        alignment: "left"
    },
    {
        id: "coaching",
        eyebrow: "PERSONAL COMMUNICATION COACH",
        title: "Confidence is a skill.",
        description: "Rehearse your investor pitch, understand your communication patterns and improve with personalized coaching.",
        display: "coaching",
        alignment: "right"
    }
]

export const previewDisplays = {
    simulated: true,
    listening: {
        label: "Possible sarcasm",
        status: "Listening"
    },
    email: {
        original: "Send it as soon as possible.",
        suggestion: "Confirm by Friday",
        status: "Suggestion ready"
    },
    coaching: {
        overall: 86,
        metrics: [
            { label: "Clarity", value: 92 },
            { label: "Tone", value: 88 },
            { label: "Pacing", value: 78 }
        ]
    }
} as const
