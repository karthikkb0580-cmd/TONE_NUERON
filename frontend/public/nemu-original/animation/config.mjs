export const animationConfig = Object.freeze({
    transition: {
        default: 0.35,
        sitting: 0.65,
        standing: 0.65,
        sleeping: 1.2,
        waking: 0.85,
        dragging: 0.18,
        landing: 0.45
    },
    physics: {
        gravity: 9.81,
        stiffness: 24,
        damping: 8,
        maximumSwing: 0.65,
        maximumDelta: 0.05
    },
    idle: {
        minimumInterval: 8,
        maximumInterval: 20,
        sleepAfter: 90
    },
    movement: {
        walkingSpeed: 110,
        runningSpeed: 220,
        turningDuration: 0.3
    }
});
