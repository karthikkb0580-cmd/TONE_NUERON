// src/services/runtimeConfig.ts
var e;
async function t() {
	let e = await fetch("/nemu-original/runtime-config.json", {
		cache: "no-store",
		signal: AbortSignal.timeout(1e4)
	});
	if (!e.ok) throw Error("Unable to load API configuration.");
	let t = await e.json();
	if (typeof t.apiBaseUrl != "string") throw Error("API URL is missing.");
	let n = new URL(t.apiBaseUrl);
	if (!["https:", "http:"].includes(n.protocol) || n.username || n.password || n.search || n.hash) throw Error("Invalid API configuration.");
	return n.href.replace(/\/+$/, "");
}
function n() {
	return e ||= t().catch((t) => {
		throw e = void 0, t;
	}), e;
}
// src/services/nemuAuth.ts
async function r(e, t) {
	let r = await n();
	if (!r) throw Error("Authentication server URL is not configured.");
	let i = new URL(r);
	if (!["http:", "https:"].includes(i.protocol)) throw Error("Invalid authentication server configuration.");
	let a = new AbortController(), o = window.setTimeout(() => a.abort(), 45e3);
	try {
		let n = await fetch(`${r.replace(/\/+$/, "")}/api/v1/auth/${e}`, {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
				Accept: "application/json"
			},
			body: JSON.stringify(t),
			signal: a.signal,
			credentials: "omit",
			cache: "no-store"
		});
		if (!(n.headers.get("content-type") || "").includes("application/json")) throw Error(`Unexpected authentication server response (HTTP ${n.status}).`);
		let i = await n.json();
		if (!n.ok) throw Object.assign(/* @__PURE__ */ Error("Authentication request failed."), { response: {
			status: n.status,
			data: i
		} });
		return i;
	} catch (e) {
		throw e instanceof DOMException && e.name === "AbortError" ? Error("The server took too long to respond. Please try again.") : e instanceof TypeError ? Error("Cannot connect to the authentication server.") : e;
	} finally {
		window.clearTimeout(o);
	}
}
function i(e) {
	if (typeof e?.access_token != "string" || typeof e?.refresh_token != "string" || !e.access_token || !e.refresh_token) throw Error("The server returned an invalid authentication session.");
	sessionStorage.setItem("access_token", e.access_token), sessionStorage.setItem("refresh_token", e.refresh_token);
}
async function a(e, t) {
	let n = await r("login", {
		email: e.trim().toLowerCase(),
		password: t
	});
	return i(n), n;
}
function o(e) {
	return r("signup/start", { email: e.trim().toLowerCase() });
}
function s(e) {
	return r("signup/resend", { email: e.trim().toLowerCase() });
}
async function c(e, t) {
	let n = await r("signup/verify", {
		email: e.trim().toLowerCase(),
		otp: t
	});
	if (typeof n?.registration_token != "string" || !n.registration_token || !Number.isFinite(n.expires_in) || n.expires_in <= 0) throw Error("Invalid email verification response.");
	return n;
}
async function l(e) {
	let t = await r("signup/complete", e);
	return i(t), t;
}
function u(e) {
	return r("forgot-password", { email: e.trim().toLowerCase() });
}
async function d(e, t, n) {
	let i = await r("reset-password", {
		email: e.trim().toLowerCase(),
		otp: t,
		new_password: n
	});
	return sessionStorage.removeItem("access_token"), sessionStorage.removeItem("refresh_token"), sessionStorage.removeItem("reset_email"), i;
}
function f(e) {
	let t = e, n = t?.response?.status, r = t?.response?.data?.detail;
	switch (n) {
		case 400: return typeof r == "string" ? r : "Invalid or expired verification request.";
		case 401: return "Incorrect email or password. Please try again.";
		case 403: return typeof r == "string" ? r : "Access denied.";
		case 404: return "Authentication endpoint unavailable.";
		case 409: return "An account already exists. Please sign in.";
		case 422: return "Please check the information you entered.";
		case 429: return "Too many attempts. Please wait before trying again.";
		case 500:
		case 502:
		case 503:
		case 504: return "Authentication service temporarily unavailable.";
		default: return t?.message || "Unable to complete authentication.";
	}
}
export { f as authError, l as completeSignup, u as forgotPassword, a as login, s as resendSignup, d as resetPassword, o as startSignup, c as verifySignup };
