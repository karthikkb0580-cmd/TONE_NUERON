import { createMate } from "./desktop-robot.mjs";
import { createBehaviorController } from "./behavior-controller.mjs";
import { createAnimationAdapter } from "./animation/adapter.mjs";

const canvas = document.getElementById("nemu");
const status = document.getElementById("status");
const controller = createBehaviorController();
const animation = createAnimationAdapter();
const reduced = matchMedia("(prefers-reduced-motion: reduce)");

let robot = null;
let request = 0;
let disposed = false;
let previous = performance.now();
let elapsed = 0;
let lastDraw = 0;

let pointerX = 0;
let pointerY = 0;
let trackingX = 0;
let trackingY = 0;
let attention = 0;
let waveStart = -Infinity;

window.nemuDesktop = {
    click() {
        controller.click();
    },

    dragging(value) {
        controller.setDragging(value);
    },

    edge(value) {
        controller.setEdge(value);
    },

    wave() {
        controller.interact();
        waveStart = elapsed;
    },

    smile() {
        controller.click();
        controller.click();
    },

    pointer(x, y) {
        const bounds = canvas.getBoundingClientRect();

        pointerX = Math.tanh(
            (x - bounds.width / 2) /
            Math.max(1, bounds.width * .42)
        );

        pointerY = Math.tanh(
            (y - bounds.height * .28) /
            Math.max(1, bounds.height * .4)
        );
    },

    getState() {
        return controller.getState();
    },

    seatAnchor() {
        return robot?.seatAnchor?.() ?? null;
    },

    dispose() {
        disposed = true;
        cancelAnimationFrame(request);
        robot?.dispose();
        robot = null;
    }
};

function frame(now) {
    if (disposed) return;

    request = requestAnimationFrame(frame);

    const delta = Math.min(
        .05,
        Math.max(0, (now - previous) / 1000)
    );

    previous = now;

    if (document.hidden || !robot) return;

    elapsed += delta;

    const behavior = controller.update(delta);
    const pose = animation.update(behavior, delta);

    const alpha = 1 - Math.exp(-delta * 7);

    trackingX += (pointerX - trackingX) * alpha;
    trackingY += (pointerY - trackingY) * alpha;

    const targetAttention =
        behavior.sleep > .2 ? 0 :
        behavior.anger > .3 ? .35 : .85;

    attention += (targetAttention - attention) * alpha;

    const waveProgress = (elapsed - waveStart) / 2.5;

    const waveLift =
        waveProgress >= 0 && waveProgress <= 1
        ? Math.sin(Math.PI * waveProgress) ** 2
        : 0;

    const gesture = {
        waveLift,
        waveSwing:
            waveLift > 0
                ? Math.sin(waveProgress * Math.PI * 6) * .30 * waveLift
                : 0,
        smile: behavior.smile,
        headTilt: 0
    };

    const interval = robot.accelerated ? 20 : 100;

    if (now - lastDraw < interval) return;

    lastDraw = now;

    robot.draw({
        t: reduced.matches ? 0 : elapsed,
        x: reduced.matches ? 0 : trackingX,
        y: reduced.matches ? 0 : trackingY,
        interest: reduced.matches ? 0 : attention,
        fly: 0,
        bank: 0,
        side: 0,
        down: 0,
        still: reduced.matches,
        stage: 0,
        dark: true,
        poseTime: elapsed,
        gesture,
        behavior: reduced.matches ? null : pose
    });
}

async function initialize() {
    try {
        const instance = await createMate(canvas);

        if (disposed) {
            instance.dispose();
            return;
        }

        robot = instance;
        status.textContent = "";
        previous = performance.now();

        request = requestAnimationFrame(frame);
    } catch (error) {
        status.textContent = "NEMU renderer unavailable";
        console.error(error);
    }
}

window.addEventListener("pagehide", () => {
    window.nemuDesktop.dispose();
});

initialize();
