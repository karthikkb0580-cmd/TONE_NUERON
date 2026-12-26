import { behaviorConfig } from "./behavior-config.mjs";

const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

const random = (min, max) =>
    min + Math.random() * (max - min);

const choose = values =>
    values[Math.floor(Math.random() * values.length)];

export function createBehaviorController(config = behaviorConfig) {
    let time = 0;
    let lastInteraction = 0;
    let state = "idle";
    let stateStart = 0;
    let stateDuration = Infinity;
    let nextIdle = config.idle.delay;
    let edge = "none";
    let edgeSince = 0;
    let dragging = false;
    let clicks = [];

    const pose = {
        sit: 0,
        sleep: 0,
        anger: 0,
        smile: 0,
        stretch: 0,
        curious: 0,
        sway: 0,
        suspended: 0,
        bounce: 0,
        yawn: 0
    };

    function transition(next, duration = Infinity) {
        if (state === next) {
            if (next === "angry" || next === "annoyed") {
                stateStart = time;
            }

            return;
        }

        state = next;
        stateStart = time;
        stateDuration = duration;
    }

    function interact() {
        lastInteraction = time;

        if (state === "sleep") {
            transition("wake", config.animation.wakeDuration);
        }
    }

    function click() {
        const wasSleeping = state === "sleep";
        interact();

        if (wasSleeping) {
            clicks = [];
            return;
        }

        clicks = clicks.filter(
            value => time - value <= config.interaction.clickWindow
        );

        clicks.push(time);

        if (clicks.length >= config.interaction.angryClicks) {
            transition("angry", config.interaction.recoveryTime);
        } else if (clicks.length >= config.interaction.annoyedClicks) {
            transition("annoyed", config.interaction.recoveryTime);
        } else if (clicks.length === 2) {
            transition("happy", config.animation.happyDuration);
        } else {
            transition("curious", config.animation.curiousDuration);
        }
    }

    function setEdge(value) {
        if (!["left", "right", "top", "none"].includes(value)) {
            return;
        }

        if (edge !== value) {
            edge = value;
            edgeSince = time;

            if (state === "sit" || state === "rest") {
                transition("idle");
            }
        }
    }

    function setDragging(value) {
        dragging = Boolean(value);
        interact();

        if (dragging) {
            transition("dragging");
        } else {
            transition("landing", config.animation.landingDuration);
        }
    }

    function update(delta) {
        const dt = clamp(
            Number.isFinite(delta) ? delta : 0,
            0,
            0.1
        );

        time += dt;

        const inactivity = time - lastInteraction;

        if (!dragging && time - stateStart >= stateDuration) {
            transition("idle");

            nextIdle = time + random(...config.idle.interval);
        }

        if (!dragging && state === "idle") {
            if (inactivity >= config.idle.sleepAfter) {
                transition("sleep");
            } else if (
                edge !== "none" &&
                time - edgeSince >= config.edge.settleDelay
            ) {
                transition("sit");
            } else if (inactivity >= config.idle.restAfter) {
                transition("rest");
            } else if (time >= nextIdle) {
                const animation = choose([
                    "stretch",
                    "curious",
                    "happy",
                    "yawn",
                    "sway"
                ]);

                transition(
                    animation,
                    config.animation[`${animation}Duration`] ?? 3
                );
            }
        }

        if (
            ["sit", "rest"].includes(state) &&
            inactivity >= config.idle.sleepAfter
        ) {
            transition("sleep");
        }

        const elapsed = time - stateStart;

        const progress = Number.isFinite(stateDuration)
            ? clamp(elapsed / stateDuration, 0, 1)
            : 0;

        const envelope = Math.sin(Math.PI * progress);

        const target = {
            sit: ["sit", "rest", "sleep"].includes(state) ? 1 : 0,
            sleep: state === "sleep" ? 1 : 0,
            anger: state === "angry" ? 1 : state === "annoyed" ? 0.55 : 0,
            smile: state === "happy" ? envelope : 0,
            stretch: ["stretch", "wake"].includes(state) ? envelope : 0,
            curious: state === "curious" ? envelope : 0,
            sway: state === "sway" ? Math.sin(elapsed * 3) * envelope : 0,
            suspended: state === "dragging" ? 1 : 0,
            bounce: state === "landing" ? Math.sin(progress * Math.PI * 2) * (1 - progress) : 0,
            yawn: state === "yawn" ? envelope : 0
        };

        const alpha = 1 - Math.exp(
            -config.animation.smoothing * dt
        );

        for (const key of Object.keys(pose)) {
            pose[key] += (target[key] - pose[key]) * alpha;
        }

        return {
            state,
            edge,
            ...pose
        };
    }

    return {
        update,
        click,
        interact,
        setEdge,
        setDragging,
        getState: () => state
    };
}
