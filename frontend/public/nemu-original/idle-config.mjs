export const idleConfig = Object.freeze({
    welcomeWaveDelay: 1.5,

    smile: {
        interval: [8, 15],
        duration: 2,
        strength: 0.85
    },

    wave: {
        interval: [25, 40],
        duration: 2.5,
        cycles: 3,
        amplitude: 0.32
    },

    blink: {
        interval: [3, 6],
        duration: 0.15
    },

    tilt: {
        interval: [12, 22],
        duration: 1.8,
        amplitude: 0.09
    },

    breathing: {
        speed: 1.8,
        amplitude: 0.006
    },

    tracking: {
        horizontal: 0.18,
        vertical: 0.12,
        smoothing: 8
    }
});
