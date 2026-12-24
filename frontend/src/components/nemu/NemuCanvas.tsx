import { useEffect, useState } from "react"
import { Canvas } from "@react-three/fiber"
import * as THREE from "three"
import NemuModel from "./NemuModel"
import NemuLighting from "./NemuLighting"
import type { ThemeMode } from "../../config/landingTheme"

interface NemuCanvasProps {
    theme: ThemeMode
}

export default function NemuCanvas({
    theme
}: NemuCanvasProps) {
    const [reducedMotion, setReducedMotion] = useState(
        () => window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches
    )

    useEffect(() => {
        const media = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        )

        const update = () => setReducedMotion(media.matches)

        media.addEventListener("change", update)

        return () => {
            media.removeEventListener("change", update)
        }
    }, [])

    return (
        <div
            className="tn-nemu-canvas"
            role="img"
            aria-label="NEMU, your AI communication companion"
        >
            <Canvas
                dpr={[1, 1.5]}
                camera={{
                    position: [0, 0.4, 6.5],
                    fov: 38
                }}
                frameloop={reducedMotion ? "demand" : "always"}
                gl={{
                    alpha: true,
                    antialias: true,
                    powerPreference: "default",
                    toneMapping: THREE.ACESFilmicToneMapping
                }}
                fallback={
                    <div className="tn-nemu-fallback">
                        NEMU
                    </div>
                }
            >
                <NemuLighting theme={theme} />

                <group rotation={[0, -0.08, 0]}>
                    <NemuModel reducedMotion={reducedMotion} />
                </group>
            </Canvas>
        </div>
    )
}
