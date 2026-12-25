import assert from "node:assert/strict";

globalThis.window = {
    matchMedia: () => ({ matches: false })
};

globalThis.document = {
    hidden: false
};

const { createIdleController } =
    await import("./idle-controller.mjs");

const controller = createIdleController();

let waveDetected = false;
let smileDetected = false;
let blinkDetected = false;

for (let frame = 0; frame < 60 * 90; frame++) {
    const state = controller.update(1 / 60);

    for (const value of Object.values(state)) {
        assert.ok(Number.isFinite(value));
    }

    assert.ok(state.smile >= 0 && state.smile <= 1);
    assert.ok(state.blink >= 0 && state.blink <= 1);

    if (state.waveLift > 0.1) waveDetected = true;
    if (state.smile > 0.1) smileDetected = true;
    if (state.blink > 0.1) blinkDetected = true;
}

assert.ok(waveDetected);
assert.ok(smileDetected);
assert.ok(blinkDetected);

document.hidden = true;

const paused = controller.update(1 / 60);

assert.ok(
    Object.values(paused).every(value => value === 0)
);

console.log("PASS: periodic hand waving");
console.log("PASS: smiling");
console.log("PASS: natural blinking");
console.log("PASS: finite animation values");
console.log("PASS: background tab handling");
