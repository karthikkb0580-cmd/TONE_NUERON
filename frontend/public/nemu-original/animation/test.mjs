import assert from "node:assert/strict";

import {
    AnimationPlayer,
    blendPoses
} from "./player.mjs";

import {
    Spring,
    DragPhysics
} from "./physics.mjs";

import { clips } from "./clips.mjs";

const player = new AnimationPlayer();

player.play(clips.idle, .35);

for (let i = 0; i < 600; i++) {
    const pose = player.update(1 / 60);

    assert(
        Object.values(pose).every(Number.isFinite)
    );
}

console.log("PASS: Idle animation");

player.play(clips.sitDown, .4);

for (let i = 0; i < 90; i++) {
    player.update(1 / 60);
}

assert(player.finished);

console.log("PASS: Sitting transition");

const blended = blendPoses(
    { bodyHeight: 0 },
    { bodyHeight: 1 },
    .5
);

assert.equal(blended.bodyHeight, .5);

console.log("PASS: Animation blending");

const spring = new Spring();

for (let i = 0; i < 600; i++) {
    spring.update(1, 1 / 60);
}

assert(Math.abs(spring.position - 1) < .001);

console.log("PASS: Spring convergence");

const physics = new DragPhysics();

for (let i = 0; i < 600; i++) {
    const result = physics.update(
        Math.sin(i / 30) * 200,
        Math.cos(i / 30) * 100,
        1 / 60,
        true
    );

    assert(
        Object.values(result).every(Number.isFinite)
    );
}

console.log("PASS: Drag physics");

for (let i = 0; i < 600; i++) {
    physics.update(0, 0, 1 / 60, false);
}

assert(Math.abs(physics.horizontal.position) < .001);
assert(Math.abs(physics.vertical.position) < .001);

console.log("PASS: Physics recovery");

for (const clip of Object.values(clips)) {
    for (let t = 0; t <= clip.duration; t += .01) {
        assert(
            Object.values(
                clip.sample(t)
            ).every(Number.isFinite)
        );
    }
}

console.log("PASS: All animation clips are finite");

console.log("ALL ANIMATION FOUNDATION TESTS PASSED");
