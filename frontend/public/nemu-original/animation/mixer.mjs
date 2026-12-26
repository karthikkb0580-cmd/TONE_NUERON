import { animationConfig } from "./clips.mjs";

export const neutralPose = Object.freeze({
    hipPitch: 0,
    kneePitch: 0,
    anklePitch: 0,
    headPitch: 0,
    headRoll: 0,
    eyeScale: 1,
    eyeTilt: 0,
    shoulderLift: 0,
    elbowBend: 0,
    bodyRoll: 0,
    bodyHeight: 0,
    legSwing: 0,
    smile: 0,
    anger: 0,
    sleeping: 0
});

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const smooth = x => x * x * (3 - 2 * x);

export function blend(a, b, weight) {
    const result = {};
    const t = clamp(weight, 0, 1);

    for (const key of Object.keys(neutralPose)) {
        const x = a[key] ?? neutralPose[key];
        const y = b[key] ?? neutralPose[key];
        result[key] = x + (y - x) * t;
    }

    return result;
}

export function sampleClip(clip, time) {
    const t = clip.loop
        ? ((time % clip.duration) + clip.duration) % clip.duration
        : clamp(time, 0, clip.duration);

    const frames = clip.frames;

    for (let i = 1; i < frames.length; i++) {
        const [start, a] = frames[i - 1];
        const [end, b] = frames[i];

        if (t <= end) {
            return blend(a, b, smooth(clamp((t - start) / (end - start), 0, 1)));
        }
    }

    return {...neutralPose, ...frames.at(-1)[1]};
}

export function createAnimationMixer(config = animationConfig) {
    let current = "idle";
    let time = 0;
    let transitionTime = config.transition;
    let pose = {...neutralPose};
    let previousPose = {...neutralPose};

    function play(name) {
        if (!config.clips[name]) name = "idle";
        if (name === current) return;

        previousPose = {...pose};
        current = name;
        time = 0;
        transitionTime = 0;
    }

    function update(delta) {
        const dt = clamp(Number.isFinite(delta) ? delta : 0, 0, .1);

        time += dt * config.speed;
        transitionTime += dt;

        const target = sampleClip(config.clips[current], time);

        pose = blend(
            previousPose,
            target,
            smooth(clamp(transitionTime / Math.max(.001, config.transition), 0, 1))
        );

        return {...pose};
    }

    return {
        play,
        update,
        getState: () => current,
        getTime: () => time
    };
}
