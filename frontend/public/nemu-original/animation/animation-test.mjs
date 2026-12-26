import assert from "node:assert/strict";
import { animationConfig } from "./clips.mjs";
import { createAnimationMixer, sampleClip } from "./mixer.mjs";
import { createAnimationAdapter } from "./adapter.mjs";

for (const [name, clip] of Object.entries(animationConfig.clips)) {
    assert.ok(clip.duration > 0);
    assert.equal(clip.frames[0][0], 0);
    assert.equal(clip.frames.at(-1)[0], clip.duration);

    for (let i = 1; i < clip.frames.length; i++) {
        assert.ok(clip.frames[i][0] > clip.frames[i - 1][0]);
    }

    for (let t = 0; t <= clip.duration; t += .01) {
        const pose = sampleClip(clip, t);
        assert.ok(Object.values(pose).every(Number.isFinite));
    }

    console.log("PASS:", name);
}

const mixer = createAnimationMixer();

for (const name of Object.keys(animationConfig.clips)) {
    mixer.play(name);

    for (let i = 0; i < 300; i++) {
        const pose = mixer.update(1 / 60);
        assert.ok(Object.values(pose).every(Number.isFinite));
    }
}

const adapter = createAnimationAdapter();

for (const state of [
    "idle", "sit", "sleep", "wake", "angry",
    "dragging", "landing", "happy", "curious"
]) {
    for (let i = 0; i < 300; i++) {
        const pose = adapter.update({state}, 1 / 60);
        assert.ok(Object.values(pose).every(Number.isFinite));
    }
}

console.log("PASS: Animation transitions");
console.log("PASS: Behavior integration");
console.log("ALL ANIMATION TESTS PASSED");
