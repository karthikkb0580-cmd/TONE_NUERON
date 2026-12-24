import { landingTheme, nemuConfig } from "../../config/landingTheme"
import type { ThemeMode } from "../../config/landingTheme"

interface NemuLightingProps {
    theme: ThemeMode
}

export default function NemuLighting({
    theme
}: NemuLightingProps) {
    const palette = landingTheme[theme]
    const lighting = nemuConfig.lighting

    return (
        <>
            <ambientLight
                intensity={lighting.ambientIntensity}
            />

            <hemisphereLight
                args={["#FFFFFF", "#48444A", 1.2]}
            />

            <directionalLight
                position={[4, 6, 5]}
                color={palette.robotLight}
                intensity={lighting.keyIntensity}
            />

            <directionalLight
                position={[-4, 2, 3]}
                color="#C9DFFF"
                intensity={lighting.fillIntensity}
            />

            <spotLight
                position={[-3, 5, -4]}
                color={palette.robotRim}
                intensity={lighting.rimIntensity * 12}
                angle={0.6}
                penumbra={1}
                decay={2}
            />

            <pointLight
                position={[0, 1, 3]}
                color="#C6E6FF"
                intensity={3}
                distance={8}
                decay={2}
            />
        </>
    )
}
