export const poseConfig = Object.freeze({
    sitting: {
        hip: -1.15,
        knee: 1.35,
        ankle: -0.20,
        height: -0.65
    },
    sleeping: {
        headPitch: 0.30,
        headRoll: 0.25,
        eyeScale: 0.06
    },
    angry: {
        headPitch: -0.14,
        eyeScale: 0.48,
        eyeTilt: 0.30,
        shoulder: 0.25,
        elbow: 0.75
    },
    stretching: {
        shoulder: 1.45,
        elbow: 0.25,
        headPitch: -0.20
    },
    dragging: {
        shoulder: 0.20,
        hip: 0.18,
        knee: 0.25
    }
});

export function calculatePose(b, time, config = poseConfig) {
    const dangle = Math.sin(time * 6) * b.suspended;
    const sleepy = Math.sin(time * 1.4) * b.sleep;
    const playful = Math.sin(time * 4) * b.sway;

    return {
        hipPitch:
            config.sitting.hip * b.sit +
            config.dragging.hip * b.suspended +
            .08 * dangle,

        kneePitch:
            config.sitting.knee * b.sit +
            config.dragging.knee * b.suspended +
            .10 * dangle,

        anklePitch:
            config.sitting.ankle * b.sit,

        headPitch:
            config.sleeping.headPitch * b.sleep +
            config.angry.headPitch * b.anger +
            config.stretching.headPitch * b.stretch +
            .12 * b.yawn,

        headRoll:
            config.sleeping.headRoll * b.sleep +
            .22 * b.curious +
            .10 * playful,

        eyeScale:
            (1 - b.sleep * (1 - config.sleeping.eyeScale)) *
            (1 - b.anger * (1 - config.angry.eyeScale)) *
            (1 - b.yawn * .65),

        eyeTilt:
            config.angry.eyeTilt * b.anger,

        shoulderLift:
            config.stretching.shoulder * b.stretch +
            config.angry.shoulder * b.anger +
            config.dragging.shoulder * b.suspended +
            .12 * dangle +
            .20 * playful,

        elbowBend:
            config.angry.elbow * b.anger +
            config.stretching.elbow * b.stretch,

        bodyRoll:
            .08 * playful +
            .06 * dangle +
            .025 * Math.sin(time * 20) * b.anger,

        bodyHeight:
            config.sitting.height * b.sit +
            .18 * b.bounce +
            .012 * sleepy +
            .05 * Math.abs(playful),

        legSwing:
            Math.sin(time * 2.8) *
            .16 * b.sit *
            (1 - b.sleep) *
            (.5 + .5 * Math.sin(time * .35)),

        smile: b.smile,
        anger: b.anger,
        sleeping: b.sleep
    };
}
