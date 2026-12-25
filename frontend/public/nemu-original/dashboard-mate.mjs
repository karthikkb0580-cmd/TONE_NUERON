import { createMate } from "./dashboard-robot.mjs";
import { createIdleController } from "./idle-controller.mjs";

export async function mountDashboardNemu(canvas, options) {
    const controller = createIdleController();
    const reduced = matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    const robot = await createMate(canvas);

    let disposed = false;
    let visible = true;
    let request = 0;
    let previous = performance.now();
    let elapsed = 0;
    let pointerX = 0;
    let pointerY = 0;
    let attention = 0;
    let targetAttention = 0;
    let lastPointer = 0;
    let lastDraw = -Infinity;

    function pointer(event) {
        const bounds = canvas.getBoundingClientRect();

        pointerX = Math.tanh(
            (event.clientX - bounds.left - bounds.width / 2)
            / Math.max(1, bounds.width * 0.42)
        );

        pointerY = Math.tanh(
            (event.clientY - bounds.top - bounds.height * 0.28)
            / Math.max(1, bounds.height * 0.4)
        );

        targetAttention = 1;
        lastPointer = performance.now();

        controller.setPointer(pointerX, pointerY);
    }

    function resetPointer() {
        targetAttention = 0;
        controller.resetPointer();
    }

    function frame(now) {
        if (disposed) return;

        request = requestAnimationFrame(frame);

        const delta = Math.min(
            0.05,
            Math.max(0, (now - previous) / 1000)
        );

        previous = now;

        if (document.hidden || !visible) return;

        const still = reduced.matches;

        if (now - lastPointer > 2400) {
            targetAttention = 0;
        }

        attention +=
            (targetAttention - attention) *
            (1 - Math.exp(-delta * 7));

        if (!still) elapsed += delta;

        const gesture = controller.update(delta);

        const interval = robot.accelerated ? 16 : 100;

        if (now - lastDraw < interval) return;

        lastDraw = now;

        robot.draw({
            t: still ? 0 : elapsed,
            x: still ? 0 : pointerX,
            y: still ? 0 : pointerY,
            interest: still ? 0 : attention,
            fly: 0,
            bank: 0,
            side: -1,
            down: 0,
            still,
            stage: 0,
            dark: options.getTheme() === "dark",
            poseTime: elapsed,
            gesture
        });
    }

    const observer = new IntersectionObserver(entries => {
        visible = entries[0]?.isIntersecting ?? true;
    });

    observer.observe(canvas);

    window.addEventListener("pointermove", pointer);
    window.addEventListener("blur", resetPointer);

    request = requestAnimationFrame(frame);

    return {
        smile() {
            return controller.trigger("smile");
        },

        wave() {
            return controller.trigger("wave");
        },

        dispose() {
            if (disposed) return;

            disposed = true;

            cancelAnimationFrame(request);
            observer.disconnect();

            window.removeEventListener(
                "pointermove",
                pointer
            );

            window.removeEventListener(
                "blur",
                resetPointer
            );

            robot.dispose();
        }
    };
}
