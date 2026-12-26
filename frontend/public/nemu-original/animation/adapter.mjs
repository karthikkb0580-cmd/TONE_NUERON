import { createAnimationMixer } from "./mixer.mjs";

export function createAnimationAdapter() {
    const mixer = createAnimationMixer();

    const states = {
        idle: "idle",
        rest: "sit",
        sit: "sit",
        sleep: "sleep",
        wake: "stretch",
        stretch: "stretch",
        curious: "curious",
        happy: "happy",
        annoyed: "angry",
        angry: "angry",
        dragging: "dragging",
        landing: "landing",
        yawn: "stretch",
        sway: "happy"
    };

    function update(behavior, delta) {
        mixer.play(states[behavior.state] ?? "idle");

        const pose = mixer.update(delta);
        const time = mixer.getTime();

        if (behavior.state === "sit" || behavior.state === "rest") {
            const weight = Math.min(1, time / 1.4);
            pose.legSwing = Math.sin(time * 2.4) * .14 * weight;
        }

        if (behavior.state === "sleep") {
            pose.bodyHeight += Math.sin(time * 1.5) * .015;
        }

        return pose;
    }

    return {update};
}
