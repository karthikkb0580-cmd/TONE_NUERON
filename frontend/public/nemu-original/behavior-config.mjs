export const behaviorConfig = Object.freeze({
    idle: {
        delay: 6,
        interval: [8, 18],
        sleepAfter: 90,
        restAfter: 35
    },
    interaction: {
        clickWindow: 2.5,
        annoyedClicks: 4,
        angryClicks: 7,
        recoveryTime: 6
    },
    edge: {
        threshold: 45,
        settleDelay: 2
    },
    animation: {
        smoothing: 7,
        stretchDuration: 3,
        curiousDuration: 2,
        happyDuration: 2.5,
        yawnDuration: 3,
        swayDuration: 4,
        landingDuration: 0.8,
        wakeDuration: 2.5
    }
});
