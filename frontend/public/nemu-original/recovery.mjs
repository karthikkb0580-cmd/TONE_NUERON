import {
    forgotPassword,
    resetPassword,
    authError
} from "./auth-runtime/auth.js?v=1798182486";

const dialog = document.getElementById("auth");
const form = document.getElementById("nemuRecovery");
const login = document.getElementById("login");
const signup = document.getElementById("join");
const email = document.getElementById("recoveryEmail");
const otp = document.getElementById("recoveryOtp");
const password = document.getElementById("recoveryPassword");
const confirm = document.getElementById("recoveryConfirm");
const details = document.getElementById("recoveryDetails");
const submit = document.getElementById("recoverySubmit");
const resend = document.getElementById("recoveryResend");
const back = document.getElementById("recoveryBack");
const status = document.getElementById("recoveryStatus");
const title = document.getElementById("authTitle");
const note = document.getElementById("authNote");

let recoveryStage = "email";
let recoveryBusy = false;
let verifiedEmail = "";
let cooldownTimer = null;
let cooldownUntil = 0;

function stopCooldown() {
    clearInterval(cooldownTimer);
    cooldownTimer = null;
    cooldownUntil = 0;
}

function updateCooldown() {
    const seconds = Math.max(
        0,
        Math.ceil((cooldownUntil - Date.now()) / 1000)
    );

    resend.disabled = recoveryBusy || seconds > 0;

    resend.textContent = seconds > 0
        ? `Resend in ${seconds}s`
        : "Resend code";

    if (seconds === 0) {
        stopCooldown();
    }
}

function startCooldown() {
    stopCooldown();
    cooldownUntil = Date.now() + 60000;
    updateCooldown();
    cooldownTimer = setInterval(updateCooldown, 1000);
}

function setBusy(value) {
    recoveryBusy = value;
    submit.disabled = value;
    back.disabled = value;
    dialog.setAttribute("aria-busy", String(value));
    updateCooldown();
}

function setStage(value) {
    recoveryStage = value;

    const isReset = value === "reset";

    details.hidden = !isReset;
    email.readOnly = isReset;

    for (const field of [otp, password, confirm]) {
        field.disabled = !isReset;
        field.required = isReset;
    }

    title.textContent = isReset
        ? "Reset password"
        : "Forgot password?";

    note.textContent = isReset
        ? "Enter your verification code and choose a new password."
        : "Enter your registered email address.";

    submit.textContent = isReset
        ? "Update password"
        : "Send verification code";
}

function clearRecovery() {
    stopCooldown();
    form.reset();
    form.hidden = true;
    status.textContent = "";
    verifiedEmail = "";
    recoveryBusy = false;
    dialog.setAttribute("aria-busy", "false");
}

function openRecovery() {
    if (dialog.getAttribute("aria-busy") === "true") return;

    clearRecovery();

    email.value = document.getElementById("loginEmail").value;

    login.hidden = true;
    signup.hidden = true;
    form.hidden = false;

    setStage("email");
    setBusy(false);

    if (!dialog.open) {
        dialog.showModal();
    }

    email.focus();
}

function returnToLogin(message = "") {
    const previousEmail = verifiedEmail || email.value;

    clearRecovery();

    signup.hidden = true;
    login.hidden = false;

    title.textContent = "Sign in";
    note.textContent = "Your private communication workspace.";

    document.getElementById("loginEmail").value = previousEmail;
    document.getElementById("loginPassword").value = "";
    document.getElementById("loginStatus").textContent = message;
    document.getElementById("loginPassword").focus();
}

document.getElementById("nemuForgotLink")
    .addEventListener("click", openRecovery);

back.addEventListener("click", () => {
    if (!recoveryBusy) returnToLogin();
});

form.addEventListener("submit", async event => {
    event.preventDefault();

    if (recoveryBusy) return;

    status.textContent = "";

    if (
        recoveryStage === "reset" &&
        password.value !== confirm.value
    ) {
        status.textContent = "Passwords do not match.";
        return;
    }

    setBusy(true);

    try {
        if (recoveryStage === "email") {
            submit.textContent = "Sending code...";

            verifiedEmail = email.value.trim().toLowerCase();

            await forgotPassword(verifiedEmail);

            setStage("reset");

            status.textContent =
                "If this email is registered, a reset code has been sent.";

            startCooldown();
            otp.focus();
        } else {
            submit.textContent = "Updating password...";

            await resetPassword(
                verifiedEmail,
                otp.value.trim(),
                password.value
            );

            returnToLogin(
                "Password updated successfully. Please sign in."
            );
        }
    } catch (error) {
        status.textContent = authError(error);
    } finally {
        setBusy(false);

        if (!form.hidden) {
            setStage(recoveryStage);
        }
    }
});

resend.addEventListener("click", async () => {
    if (
        recoveryBusy ||
        recoveryStage !== "reset" ||
        Date.now() < cooldownUntil
    ) return;

    setBusy(true);

    try {
        await forgotPassword(verifiedEmail);

        otp.value = "";
        status.textContent =
            "If this email is registered, a new code has been sent.";

        startCooldown();
    } catch (error) {
        status.textContent = authError(error);
    } finally {
        setBusy(false);
    }
});

dialog.addEventListener("cancel", event => {
    if (recoveryBusy) event.preventDefault();
});

dialog.addEventListener("click", event => {
    if (
        recoveryBusy &&
        (
            event.target === dialog ||
            event.target.closest(".close")
        )
    ) {
        event.preventDefault();
        event.stopImmediatePropagation();
    }
}, true);

dialog.addEventListener("close", clearRecovery);

for (const id of ["signin", "signup"]) {
    document.getElementById(id)
        .addEventListener("click", () => {
            if (!recoveryBusy) clearRecovery();
        }, true);
}

const requested = new URLSearchParams(location.search).get("auth");

if (requested === "forgot") {
    const url = new URL(location.href);
    url.searchParams.delete("auth");
    history.replaceState(null, "", url.pathname + url.search + url.hash);
    openRecovery();
}
