import assert from "node:assert/strict";

import { createBehaviorController } from "./behavior-controller.mjs";
import { calculatePose } from "./behavior-poses.mjs";

function advance(controller, seconds) {
    let result;

    for (let i = 0; i < Math.ceil(seconds * 60); i++) {
        result = controller.update(1 / 60);
    }

    return result;
}

const angry = createBehaviorController();

for (let i = 0; i < 7; i++) {
    angry.click();
    advance(angry, 0.1);
}

assert.equal(angry.getState(), "angry");

console.log("PASS: Repeated clicks trigger anger");

advance(angry, 7);

assert.notEqual(angry.getState(), "angry");

console.log("PASS: Anger recovery");

const edge = createBehaviorController();

edge.setEdge("right");

advance(edge, 3);

assert.equal(edge.getState(), "sit");

console.log("PASS: Edge sitting");

const sleeping = createBehaviorController();

advance(sleeping, 110);

assert.equal(sleeping.getState(), "sleep");

console.log("PASS: Inactivity triggers sleep");

sleeping.interact();

assert.equal(sleeping.getState(), "wake");

console.log("PASS: Interaction wakes NEMU");

const drag = createBehaviorController();

drag.setDragging(true);

assert.equal(drag.getState(), "dragging");

drag.setDragging(false);

assert.equal(drag.getState(), "landing");

console.log("PASS: Drag and landing transitions");

const idle = createBehaviorController();

for (let i = 0; i < 6000; i++) {
    const behavior = idle.update(1 / 60);
    const pose = calculatePose(behavior, i / 60);

    assert.notEqual(behavior.state, "wave");

    for (const value of Object.values(pose)) {
        assert.ok(Number.isFinite(value));
    }
}

console.log("PASS: Finite procedural animation poses");
console.log("PASS: No automatic idle waving");
console.log("All behavior tests passed");
