export const landingTheme = {
    light: {
        background: "#F5F1E8",
        surface: "#EDE8DE",
        foreground: "#252522",
        muted: "#706E68",
        accent: "#D99479",
        border: "#D8D3CA",
        robotLight: "#FFF0DC",
        robotRim: "#E9AC91",
        visor: "#142D40"
    },
    dark: {
        background: "#171717",
        surface: "#222222",
        foreground: "#F5F1E8",
        muted: "#AAA7A0",
        accent: "#E9AC91",
        border: "#383838",
        robotLight: "#E8E0D5",
        robotRim: "#D99479",
        visor: "#102535"
    }
} as const

export type ThemeMode = keyof typeof landingTheme

export const nemuConfig = {
    name: "NEMU",
    modelPath: "/models/nemu.glb",
    animation: {
        transitionDuration: 1.35,
        landingDuration: 0.45,
        headTrackingStrength: 0.25,
        eyeTrackingStrength: 0.18,
        idleBreathingStrength: 0.008,
        flightHeight: 0.65,
        blinkDuration: 0.15
    },
    lighting: {
        ambientIntensity: 0.65,
        keyIntensity: 3.2,
        fillIntensity: 1.2,
        rimIntensity: 2.4
    }
} as const
