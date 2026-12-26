export function clamp(value, min = 0, max = 1) {
    return Math.max(min, Math.min(max, value));
}

export function lerp(a, b, t) {
    return a + (b - a) * t;
}

export function smooth(t) {
    t = clamp(t);
    return t * t * (3 - 2 * t);
}

export function blendPoses(a, b, weight) {
    const result = {};
    const keys = new Set([
        ...Object.keys(a),
        ...Object.keys(b)
    ]);

    for (const key of keys) {
        result[key] = lerp(
            a[key] ?? 0,
            b[key] ?? 0,
            clamp(weight)
        );
    }

    return result;
}

export class AnimationClip {
    constructor(name, duration, frames, loop = false) {
        if (!Number.isFinite(duration) || duration <= 0) {
            throw new Error("Invalid animation duration");
        }

        if (!frames.length) {
            throw new Error("Animation requires keyframes");
        }

        this.name = name;
        this.duration = duration;
        this.frames = [...frames].sort(
            (a, b) => a.time - b.time
        );
        this.loop = loop;
    }

    sample(time) {
        time = this.loop
            ? ((time % this.duration) + this.duration) % this.duration
            : clamp(time, 0, this.duration);

        const frames = this.frames;

        if (time <= frames[0].time) {
            return { ...frames[0].pose };
        }

        for (let i = 0; i < frames.length - 1; i++) {
            const a = frames[i];
            const b = frames[i + 1];

            if (time >= a.time && time <= b.time) {
                const duration = b.time - a.time;

                const weight = duration > 0
                    ? smooth((time - a.time) / duration)
                    : 1;

                return blendPoses(
                    a.pose,
                    b.pose,
                    weight
                );
            }
        }

        return {
            ...frames[frames.length - 1].pose
        };
    }
}

export class AnimationPlayer {
    constructor() {
        this.clip = null;
        this.time = 0;
        this.pose = {};
        this.previousPose = {};
        this.transitionTime = 0;
        this.transitionDuration = 0;
    }

    play(clip, duration = 0.35) {
        if (this.clip === clip) return;

        this.previousPose = { ...this.pose };
        this.clip = clip;
        this.time = 0;
        this.transitionTime = 0;
        this.transitionDuration = Math.max(0, duration);
    }

    update(delta) {
        if (!this.clip) return this.pose;

        delta = Number.isFinite(delta)
            ? clamp(delta, 0, 0.05)
            : 0;

        this.time += delta;
        this.transitionTime += delta;

        const target = this.clip.sample(this.time);

        const weight = this.transitionDuration === 0
            ? 1
            : smooth(
                this.transitionTime /
                this.transitionDuration
            );

        this.pose = blendPoses(
            this.previousPose,
            target,
            weight
        );

        return this.pose;
    }

    get finished() {
        return Boolean(
            this.clip &&
            !this.clip.loop &&
            this.time >= this.clip.duration
        );
    }
}
