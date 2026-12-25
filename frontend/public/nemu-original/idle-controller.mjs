import { idleConfig } from "./idle-config.mjs";

const randomBetween = ([min, max]) =>
    min + Math.random() * (max - min);

const clamp = (value, min, max) =>
    Math.max(min, Math.min(max, value));

const envelope = progress =>
    Math.sin(Math.PI * clamp(progress, 0, 1)) ** 2;

export function createIdleController(config = idleConfig) {
    let time = 0;
    let active = null;
    let blinkStart = null;
    let nextBlink = randomBetween(config.blink.interval);
    let nextSmile = randomBetween(config.smile.interval);
    let nextWave = config.welcomeWaveDelay;
    let nextTilt = randomBetween(config.tilt.interval);

    let targetX = 0;
    let targetY = 0;
    let trackingX = 0;
    let trackingY = 0;

    const motionPreference = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    function setPointer(x, y) {
        targetX = clamp(x, -1, 1);
        targetY = clamp(y, -1, 1);
    }

    function resetPointer() {
        targetX = 0;
        targetY = 0;
    }

    function trigger(type) {
        if (motionPreference.matches || active) {
            return false;
        }

        if (!["smile", "wave", "tilt"].includes(type)) {
            return false;
        }

        active = {
            type,
            start: time,
            duration: config[type].duration
        };

        return true;
    }

    function update(delta) {
        const state = {
            smile: 0,
            waveLift: 0,
            waveSwing: 0,
            blink: 0,
            headTilt: 0,
            headYaw: 0,
            headPitch: 0,
            breathing: 0
        };

        if (motionPreference.matches || document.hidden) {
            return state;
        }

        const dt = clamp(
            Number.isFinite(delta) ? delta : 0,
            0,
            0.05
        );

        time += dt;

        const smoothing =
            1 - Math.exp(-config.tracking.smoothing * dt);

        trackingX += (targetX - trackingX) * smoothing;
        trackingY += (targetY - trackingY) * smoothing;

        state.headYaw =
            trackingX * config.tracking.horizontal;

        state.headPitch =
            trackingY * config.tracking.vertical;

        state.breathing =
            Math.sin(time * config.breathing.speed) *
            config.breathing.amplitude;

        if (time >= nextBlink && blinkStart === null) {
            blinkStart = time;
        }

        if (blinkStart !== null) {
            const progress =
                (time - blinkStart) / config.blink.duration;

            if (progress >= 1) {
                blinkStart = null;

                nextBlink =
                    time + randomBetween(config.blink.interval);
            } else {
                state.blink = envelope(progress);
            }
        }

        if (!active) {
            if (time >= nextWave) {
                trigger("wave");
            } else if (time >= nextSmile) {
                trigger("smile");
            } else if (time >= nextTilt) {
                trigger("tilt");
            }
        }

        if (active) {
            const progress =
                (time - active.start) / active.duration;

            if (progress >= 1) {
                const type = active.type;

                if (type === "wave") {
                    nextWave =
                        time + randomBetween(config.wave.interval);
                }

                if (type === "smile") {
                    nextSmile =
                        time + randomBetween(config.smile.interval);
                }

                if (type === "tilt") {
                    nextTilt =
                        time + randomBetween(config.tilt.interval);
                }

                active = null;
            } else {
                const strength = envelope(progress);

                if (active.type === "smile") {
                    state.smile =
                        strength * config.smile.strength;
                }

                if (active.type === "wave") {
                    state.waveLift = strength;

                    state.waveSwing =
                        Math.sin(
                            progress *
                            Math.PI *
                            2 *
                            config.wave.cycles
                        ) *
                        config.wave.amplitude *
                        strength;

                    state.smile =
                        strength * config.smile.strength;
                }

                if (active.type === "tilt") {
                    state.headTilt =
                        strength * config.tilt.amplitude;
                }
            }
        }

        return state;
    }

    return {
        update,
        trigger,
        setPointer,
        resetPointer
    };
}
