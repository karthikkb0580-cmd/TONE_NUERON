import { animationConfig } from "./config.mjs";

export class Spring {
    constructor(
        stiffness = animationConfig.physics.stiffness,
        damping = animationConfig.physics.damping
    ) {
        this.stiffness = stiffness;
        this.damping = damping;
        this.position = 0;
        this.velocity = 0;
    }

    update(target, delta) {
        if (!Number.isFinite(target)) target = 0;
        if (!Number.isFinite(delta)) delta = 0;

        delta = Math.max(
            0,
            Math.min(delta, 0.05)
        );

        const steps = Math.max(
            1,
            Math.ceil(delta / 0.008)
        );

        const dt = delta / steps;

        for (let i = 0; i < steps; i++) {
            const acceleration =
                this.stiffness *
                (target - this.position) -
                this.damping * this.velocity;

            this.velocity += acceleration * dt;
            this.position += this.velocity * dt;
        }

        return this.position;
    }

    reset(value = 0) {
        this.position = value;
        this.velocity = 0;
    }
}

export class DragPhysics {
    constructor() {
        this.horizontal = new Spring();
        this.vertical = new Spring();
        this.rotation = new Spring(18, 6);
        this.previous = null;
    }

    update(x, y, delta, dragging) {
        let vx = 0;
        let vy = 0;

        if (
            this.previous &&
            delta > 0 &&
            dragging
        ) {
            vx = (x - this.previous.x) / delta;
            vy = (y - this.previous.y) / delta;
        }

        this.previous = { x, y };

        const limit =
            animationConfig.physics.maximumSwing;

        const constrain = value =>
            Math.max(-limit, Math.min(limit, value));

        const horizontal = this.horizontal.update(
            dragging ? constrain(-vx / 1200) : 0,
            delta
        );

        const vertical = this.vertical.update(
            dragging ? constrain(-vy / 1200) : 0,
            delta
        );

        const rotation = this.rotation.update(
            dragging ? constrain(-vx / 1800) : 0,
            delta
        );

        return {
            horizontal,
            vertical,
            rotation
        };
    }

    reset() {
        this.horizontal.reset();
        this.vertical.reset();
        this.rotation.reset();
        this.previous = null;
    }
}
