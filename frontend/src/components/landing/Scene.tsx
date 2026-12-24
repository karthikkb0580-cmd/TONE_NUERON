import { lazy, Suspense } from "react"
import type { ThemeMode } from "../../config/landingTheme"
import type { LandingScene } from "../../config/landingContent"

const NemuCanvas = lazy(() => import("../nemu/NemuCanvas"))

interface SceneProps {
    theme: ThemeMode
    scene: LandingScene
    index: number
}

export default function Scene({ scene, index, theme }: SceneProps) {
    return (
        <section
            id={scene.id}
            data-scene={scene.display}
            data-alignment={scene.alignment}
            className={`tn-scene tn-scene--${scene.alignment}`}
        >
            <div className="tn-scene-inner">
                <div className="tn-scene-content">
                    <div className="tn-eyebrow">
                        <span className="tn-eyebrow-dot" />
                        {scene.eyebrow}
                    </div>

                    <h1 className="tn-scene-title" role="heading" aria-level={index === 0 ? 1 : 2}>
                        {scene.title}
                    </h1>

                    <p className="tn-scene-description">
                        {scene.description}
                    </p>

                    {scene.display !== "idle" && (
                        <span className="tn-demo-label">
                            Illustrative product experience
                        </span>
                    )}
                </div>

                <div
                    className="tn-model-anchor"
                    data-model-anchor={scene.id}
                >
                    {index === 0 && (
                        <Suspense fallback={
                            <div className="tn-nemu-fallback">
                                Meet NEMU
                            </div>
                        }>
                            <NemuCanvas theme={theme} />
                        </Suspense>
                    )}
                </div>
            </div>

            <span className="tn-section-number" aria-hidden="true">
                {String(index + 1).padStart(2, "0")}
            </span>
        </section>
    )
}

