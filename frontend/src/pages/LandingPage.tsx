import type { CSSProperties } from "react"
import Scene from "../components/landing/Scene"
import ThemeToggle from "../components/landing/ThemeToggle"
import AuthActions from "../components/landing/AuthActions"
import { landingScenes } from "../config/landingContent"
import { landingTheme } from "../config/landingTheme"
import { useLandingTheme } from "../hooks/useLandingTheme"
import "../styles/landing.css"

export default function LandingPage() {
    const { theme, toggleTheme } = useLandingTheme()
    const palette = landingTheme[theme]

    const variables = {
        "--tn-background": palette.background,
        "--tn-surface": palette.surface,
        "--tn-foreground": palette.foreground,
        "--tn-muted": palette.muted,
        "--tn-accent": palette.accent,
        "--tn-border": palette.border
    } as CSSProperties

    return (
        <main
            className="tn-landing"
            data-theme={theme}
            style={variables}
        >
            <ThemeToggle
                theme={theme}
                onToggle={toggleTheme}
            />

            <div className="tn-brand">
                <span className="tn-brand-symbol" aria-hidden="true">
                    <span />
                    <span />
                    <span />
                    <span />
                </span>

                <span>Tone Neuron</span>
            </div>

            <div className="tn-scenes">
                {landingScenes.map((scene, index) => (
                    <Scene
                        key={scene.id}
                        scene={scene}
                        index={index}
                        theme={theme}
                    />
                ))}
            </div>

            <section className="tn-final-section">
                <div className="tn-eyebrow">
                    <span className="tn-eyebrow-dot" />
                    YOUR COMMUNICATION COMPANION
                </div>

                <h2>
                    Better conversations.
                    <br />
                    Stronger connections.
                </h2>

                <p>
                    Communicate with clarity, confidence and understanding.
                    Let NEMU help you find the right words.
                </p>

                <AuthActions />
            </section>

            <div className="tn-fixed-auth">
                <AuthActions />
            </div>
        </main>
    )
}

