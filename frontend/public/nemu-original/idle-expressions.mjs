export const expressionConfig = {
    eyeColor: "#FFF4E3",
    glowColor: "#FFF4E3",
    eyeWidth: 0.065,
    eyeHeight: 0.27,
    eyeSpacing: 0.18,
    eyeY: 0.43,
    smileY: 0.69
};

export function drawExpression(
    ctx,
    width,
    height,
    state,
    config = expressionConfig
) {
    const smile = Math.max(
        0,
        Math.min(1, state.smile)
    );

    const blink = Math.max(
        0,
        Math.min(1, state.blink)
    );

    const centerX = width * 0.5;
    const centerY = height * config.eyeY;

    const eyeWidth = width * config.eyeWidth;

    const eyeHeight = Math.max(
        2,
        height * config.eyeHeight * (1 - blink)
    );

    ctx.save();

    ctx.fillStyle = config.eyeColor;
    ctx.strokeStyle = config.eyeColor;
    ctx.shadowColor = config.glowColor;
    ctx.shadowBlur = width * 0.025;
    ctx.lineCap = "round";

    for (const direction of [-1, 1]) {
        const x =
            centerX +
            direction * width * config.eyeSpacing;

        if (smile > 0.45 && blink < 0.7) {
            ctx.beginPath();

            ctx.lineWidth = eyeWidth * 0.55;

            ctx.moveTo(
                x - eyeWidth,
                centerY + eyeHeight * 0.15
            );

            ctx.quadraticCurveTo(
                x,
                centerY - eyeHeight * 0.65,
                x + eyeWidth,
                centerY + eyeHeight * 0.15
            );

            ctx.stroke();
        } else {
            ctx.beginPath();

            ctx.ellipse(
                x,
                centerY,
                eyeWidth * 0.5,
                eyeHeight * 0.5,
                0,
                0,
                Math.PI * 2
            );

            ctx.fill();
        }
    }

    if (smile > 0.01) {
        ctx.globalAlpha = smile;
        ctx.lineWidth = width * 0.012;

        const y = height * config.smileY;
        const mouthWidth = width * 0.075;

        ctx.beginPath();

        ctx.moveTo(centerX - mouthWidth, y);

        ctx.quadraticCurveTo(
            centerX,
            y + height * 0.12 * smile,
            centerX + mouthWidth,
            y
        );

        ctx.stroke();
    }

    ctx.restore();
}
