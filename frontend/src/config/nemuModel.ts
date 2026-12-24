export const nemuModelConfig = {
    colors: {
        shell: "#F2EEE5",
        joints: "#33383E",
        visor: "#101F2B",
        eyes: "#9EE8FF",
        accent: "#D99479",
        metal: "#A6ADB5",
        core: "#FFD5A0"
    },
    materials: {
        shellRoughness: 0.26,
        shellMetalness: 0.18,
        visorRoughness: 0.12,
        visorMetalness: 0.65
    },
    dimensions: {
        head: [1.65, 1.3, 1.15],
        visor: [1.4, 0.86, 0.25],
        body: [0.95, 1.05, 0.72],
        arm: [0.29, 0.72, 0.32],
        leg: [0.32, 0.48, 0.35],
        foot: [0.45, 0.23, 0.64]
    },
    motion: {
        floatAmplitude: 0.055,
        floatSpeed: 1.8,
        trackingStrength: 0.28,
        damping: 5
    }
} as const
