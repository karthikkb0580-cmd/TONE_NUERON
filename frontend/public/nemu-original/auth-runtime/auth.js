// \0rolldown/runtime.js
var e = Object.defineProperty, t = (t, n) => {
	let r = {};
	for (var i in t) e(r, i, {
		get: t[i],
		enumerable: !0
	});
	return n || e(r, Symbol.toStringTag, { value: "Module" }), r;
};
// node_modules/axios/lib/helpers/bind.js
function n(e, t) {
	return function() {
		return e.apply(t, arguments);
	};
}
// node_modules/axios/lib/utils.js
var { toString: r } = Object.prototype, { getPrototypeOf: i } = Object, { iterator: a, toStringTag: o } = Symbol, s = (({ hasOwnProperty: e }) => (t, n) => e.call(t, n))(Object.prototype), c = (e) => typeof e == "string" && (e === "__proto__" || e === "constructor" || e === "prototype"), l = (e, t, n) => e === Object.prototype || !n && t === null, u = (e) => {
	if (!Object.isExtensible(e)) return !1;
	let t = Object.getOwnPropertyNames(e);
	return Object.getOwnPropertySymbols && t.push(...Object.getOwnPropertySymbols(e)), t.every((t) => {
		if (c(t)) return !1;
		let n = Object.getOwnPropertyDescriptor(e, t);
		return !!n && n.configurable && n.writable === !0;
	});
}, d = (e, t) => {
	let n = e, r = [];
	for (; n != null;) {
		if (r.indexOf(n) !== -1) return !1;
		r.push(n);
		let a = i(n);
		if (l(n, a, n === e)) return !1;
		if (s(n, t)) return !0;
		n = a;
	}
	return !1;
}, f = (e, t) => e != null && d(e, t) ? e[t] : void 0, p = (e) => {
	if (e == null || typeof e != "object" && typeof e != "function") return e;
	let t = i(e);
	if (t === null && u(e)) return e;
	let n = Object.create(null), r = Object.create(null), a = [], o = e;
	for (; o != null && a.indexOf(o) === -1;) {
		a.push(o);
		let u = o === e ? t : i(o);
		if (l(o, u, o === e)) break;
		let d = Object.getOwnPropertyNames(o);
		Object.getOwnPropertySymbols && d.push(...Object.getOwnPropertySymbols(o));
		for (let t of d) c(t) || s(r, t) || (n[t] = e[t], r[t] = !0);
		o = u;
	}
	return n;
}, m = ((e) => (t) => {
	let n = r.call(t);
	return e[n] || (e[n] = n.slice(8, -1).toLowerCase());
})(Object.create(null)), h = (e) => (e = e.toLowerCase(), (t) => m(t) === e), g = (e) => (t) => typeof t === e, { isArray: _ } = Array, v = g("undefined");
function y(e) {
	return e !== null && !v(e) && e.constructor !== null && !v(e.constructor) && C(e.constructor.isBuffer) && e.constructor.isBuffer(e);
}
var b = h("ArrayBuffer");
function x(e) {
	let t;
	return t = typeof ArrayBuffer < "u" && ArrayBuffer.isView ? ArrayBuffer.isView(e) : e && e.buffer && b(e.buffer), t;
}
var S = g("string"), C = g("function"), ee = g("number"), w = (e) => typeof e == "object" && !!e, T = (e) => e === !0 || e === !1, E = (e) => {
	if (!w(e)) return !1;
	let t = i(e);
	return (t === null || t === Object.prototype || i(t) === null) && (l(e, t, !0) || !s(e, o) && !s(e, a));
}, te = (e) => {
	if (!w(e) || y(e)) return !1;
	try {
		return Object.keys(e).length === 0 && Object.getPrototypeOf(e) === Object.prototype;
	} catch {
		return !1;
	}
}, D = h("Date"), O = h("File"), ne = (e) => !!(e && e.uri !== void 0), re = (e) => e && e.getParts !== void 0, k = h("Blob"), A = h("FileList"), j = h("Set"), M = (e) => w(e) && C(e.pipe);
function N() {
	return typeof globalThis < "u" ? globalThis : typeof self < "u" ? self : typeof window < "u" ? window : typeof global < "u" ? global : {};
}
var ie = N(), ae = ie.FormData === void 0 ? void 0 : ie.FormData, oe = (e) => {
	if (!e) return !1;
	if (ae && e instanceof ae) return !0;
	let t = i(e);
	if (!t || t === Object.prototype || !C(e.append)) return !1;
	let n = m(e);
	return n === "formdata" || n === "object" && C(e.toString) && e.toString() === "[object FormData]";
}, se = h("URLSearchParams"), [ce, le, P, F] = [
	"ReadableStream",
	"Request",
	"Response",
	"Headers"
].map(h), I = (e) => e.trim ? e.trim() : e.replace(/^[\s\uFEFF\xA0]+|[\s\uFEFF\xA0]+$/g, "");
function L(e, t, { allOwnKeys: n = !1 } = {}) {
	if (e == null) return;
	let r, i;
	if (typeof e != "object" && (e = [e]), _(e)) for (r = 0, i = e.length; r < i; r++) t.call(null, e[r], r, e);
	else {
		if (y(e)) return;
		let i = n ? Object.getOwnPropertyNames(e) : Object.keys(e), a = i.length, o;
		for (r = 0; r < a; r++) o = i[r], t.call(null, e[o], o, e);
	}
}
function ue(e, t) {
	if (y(e)) return null;
	t = t.toLowerCase();
	let n = Object.keys(e), r = n.length, i;
	for (; r-- > 0;) if (i = n[r], t === i.toLowerCase()) return i;
	return null;
}
var R = typeof globalThis < "u" ? globalThis : typeof self < "u" ? self : typeof window < "u" ? window : global, de = (e) => !v(e) && e !== R;
function fe(...e) {
	let { caseless: t, skipUndefined: n } = de(this) && this || {}, r = {}, i = t ? Object.create(null) : null, a = (e, t) => {
		if (t === "__proto__" || t === "constructor" || t === "prototype") return;
		let a = t;
		if (i && typeof t == "string") {
			let e = t.toLowerCase(), n = i[e];
			n !== void 0 && s(r, n) ? a = n : i[e] = t;
		}
		let o = s(r, a) ? r[a] : void 0;
		E(o) && E(e) ? r[a] = fe(o, e) : E(e) ? r[a] = fe({}, e) : _(e) ? r[a] = e.slice() : n && v(e) || (r[a] = e);
	};
	for (let t = 0, n = e.length; t < n; t++) {
		let n = e[t];
		if (!n || y(n)) continue;
		if (typeof n != "object" || _(n)) {
			L(n, a);
			continue;
		}
		let r = Object.keys(n);
		for (let e = 0, t = r.length; e < t; e++) a(n[r[e]], r[e]);
		if (!Object.getOwnPropertySymbols) continue;
		let i = Object.getOwnPropertySymbols(n);
		for (let e = 0; e < i.length; e++) {
			let t = i[e];
			we.call(n, t) && a(n[t], t);
		}
	}
	return r;
}
var pe = (e, t, r, { allOwnKeys: i } = {}) => (L(t, (t, i) => {
	r && C(t) ? Object.defineProperty(e, i, {
		__proto__: null,
		value: n(t, r),
		writable: !0,
		enumerable: !0,
		configurable: !0
	}) : Object.defineProperty(e, i, {
		__proto__: null,
		value: t,
		writable: !0,
		enumerable: !0,
		configurable: !0
	});
}, { allOwnKeys: i }), e), me = (e) => (e.charCodeAt(0) === 65279 && (e = e.slice(1)), e), he = (e, t, n, r) => {
	e.prototype = Object.create(t.prototype, r), Object.defineProperty(e.prototype, "constructor", {
		__proto__: null,
		value: e,
		writable: !0,
		enumerable: !1,
		configurable: !0
	}), Object.defineProperty(e, "super", {
		__proto__: null,
		value: t.prototype
	}), n && Object.assign(e.prototype, n);
}, ge = (e, t, n, r) => {
	let a, o, s, c = {};
	if (t ||= {}, e == null) return t;
	do {
		for (a = Object.getOwnPropertyNames(e), o = a.length; o-- > 0;) s = a[o], r && !r(s, e, t) || c[s] || (t[s] = e[s], c[s] = !0);
		e = n !== !1 && i(e);
	} while (e && (!n || n(e, t)) && e !== Object.prototype);
	return t;
}, _e = (e, t, n) => {
	e = String(e), (n === void 0 || n > e.length) && (n = e.length), n -= t.length;
	let r = e.indexOf(t, n);
	return r !== -1 && r === n;
}, ve = (e) => {
	if (!e) return null;
	if (_(e)) return e;
	let t = e.length;
	if (!Number.isSafeInteger(t) || t < 0 || t > 4294967295) return null;
	let n = /* @__PURE__ */ new Set(), r = /* @__PURE__ */ new Set(), a = e;
	for (; a != null && n.size < t;) {
		if (r.has(a)) return null;
		r.add(a);
		let o = i(a);
		if (l(a, o, a === e)) break;
		Object.getOwnPropertyNames(a).forEach((e) => {
			let r = +e;
			Number.isInteger(r) && r >= 0 && r < t && String(r) === e && s(a, e) && n.add(r);
		}), a = o;
	}
	if (n.size !== t) return null;
	let o = Array(t);
	for (; t-- > 0;) o[t] = e[t];
	return o;
}, ye = ((e) => (t) => e && t instanceof e)(typeof Uint8Array < "u" && i(Uint8Array)), be = (e, t) => {
	let n = (e && e[a]).call(e), r;
	for (; (r = n.next()) && !r.done;) {
		let n = r.value;
		t.call(e, n[0], n[1]);
	}
}, xe = (e, t) => {
	let n, r = [];
	for (; (n = e.exec(t)) !== null;) r.push(n);
	return r;
}, Se = h("HTMLFormElement"), Ce = (e) => e.toLowerCase().replace(/[-_\s]([a-z\d])(\w*)/g, function(e, t, n) {
	return t.toUpperCase() + n;
}), { propertyIsEnumerable: we } = Object.prototype, Te = h("RegExp"), Ee = (e, t) => {
	let n = Object.getOwnPropertyDescriptors(e), r = {};
	L(n, (n, i) => {
		let a;
		(a = t(n, i, e)) !== !1 && (r[i] = a || n);
	}), Object.defineProperties(e, r);
}, De = (e) => {
	Ee(e, (t, n) => {
		if (C(e) && [
			"arguments",
			"caller",
			"callee"
		].includes(n)) return !1;
		let r = e[n];
		C(r) && (t.enumerable = !1, "writable" in t ? t.writable = !1 : t.set ||= () => {
			throw Error("Can not rewrite read-only method '" + n + "'");
		});
	});
}, Oe = (e, t) => {
	let n = {}, r = (e) => {
		e.forEach((e) => {
			n[e] = !0;
		});
	};
	return _(e) ? r(e) : r(String(e).split(t)), n;
}, ke = () => {}, Ae = (e, t) => e != null && Number.isFinite(e = +e) ? e : t;
function je(e) {
	return !!(e && C(e.append) && e[o] === "FormData" && e[a]);
}
var Me = (e, t) => {
	let n = /* @__PURE__ */ new WeakSet(), r = C(t) ? t : null, i = (e) => {
		if (w(e)) {
			if (n.has(e)) return;
			if (y(e)) return e;
			if (!("toJSON" in e)) {
				n.add(e);
				let t;
				if (j(e)) {
					t = [];
					for (let n of e) {
						let e = i(r ? r(n, void 0) : n);
						!v(e) && t.push(e);
					}
				} else t = _(e) ? [] : {}, L(e, (e, n) => {
					let a = i(r ? r(e, n) : e);
					!v(a) && (t[n] = a);
				});
				return n.delete(e), t;
			}
		}
		return e;
	};
	return i(e);
}, Ne = h("AsyncFunction"), Pe = (e) => e && (w(e) || C(e)) && C(e.then) && C(e.catch), Fe = ((e, t) => e ? setImmediate : t ? ((e, t) => (R.addEventListener("message", ({ source: n, data: r }) => {
	n === R && r === e && t.length && t.shift()();
}, !1), (n) => {
	t.push(n), R.postMessage(e, "*");
}))(`axios@${Math.random()}`, []) : (e) => setTimeout(e))(typeof setImmediate == "function", C(R.postMessage)), Ie = typeof queueMicrotask < "u" ? queueMicrotask.bind(R) : typeof process < "u" && process.nextTick || Fe, Le = (e) => e != null && C(e[a]), z = {
	isArray: _,
	isArrayBuffer: b,
	isBuffer: y,
	isFormData: oe,
	isArrayBufferView: x,
	isString: S,
	isNumber: ee,
	isBoolean: T,
	isObject: w,
	isPlainObject: E,
	isEmptyObject: te,
	isReadableStream: ce,
	isRequest: le,
	isResponse: P,
	isHeaders: F,
	isUndefined: v,
	isDate: D,
	isFile: O,
	isReactNativeBlob: ne,
	isReactNative: re,
	isBlob: k,
	isRegExp: Te,
	isFunction: C,
	isStream: M,
	isURLSearchParams: se,
	isTypedArray: ye,
	isFileList: A,
	forEach: L,
	merge: fe,
	extend: pe,
	trim: I,
	stripBOM: me,
	inherits: he,
	toFlatObject: ge,
	kindOf: m,
	kindOfTest: h,
	endsWith: _e,
	toArray: ve,
	forEachEntry: be,
	matchAll: xe,
	isHTMLForm: Se,
	hasOwnProperty: s,
	hasOwnProp: s,
	hasOwnInPrototypeChain: d,
	getSafeProp: f,
	toSafeFlatObject: p,
	reduceDescriptors: Ee,
	freezeMethods: De,
	toObjectSet: Oe,
	toCamelCase: Ce,
	noop: ke,
	toFiniteNumber: Ae,
	findKey: ue,
	global: R,
	isContextDefined: de,
	isSpecCompliantForm: je,
	toJSONObject: Me,
	isAsyncFn: Ne,
	isThenable: Pe,
	setImmediate: Fe,
	asap: Ie,
	isIterable: Le,
	isSafeIterable: (e) => e != null && d(e, a) && Le(e)
}, Re = z.toObjectSet([
	"age",
	"authorization",
	"content-length",
	"content-type",
	"etag",
	"expires",
	"from",
	"host",
	"if-modified-since",
	"if-unmodified-since",
	"last-modified",
	"location",
	"max-forwards",
	"proxy-authorization",
	"referer",
	"retry-after",
	"user-agent"
]), ze = (e) => {
	let t = Object.create(null), n, r, i;
	return e && e.split("\n").forEach(function(e) {
		i = e.indexOf(":"), n = e.substring(0, i).trim().toLowerCase(), r = e.substring(i + 1).trim();
		let a = z.hasOwnProp(t, n);
		!n || a && z.hasOwnProp(Re, n) || (n === "set-cookie" ? a ? t[n].push(r) : t[n] = [r] : t[n] = a ? t[n] + ", " + r : r);
	}), t;
};
// node_modules/axios/lib/helpers/sanitizeHeaderValue.js
function Be(e) {
	let t = 0, n = e.length;
	for (; t < n;) {
		let n = e.charCodeAt(t);
		if (n !== 9 && n !== 32) break;
		t += 1;
	}
	for (; n > t;) {
		let t = e.charCodeAt(n - 1);
		if (t !== 9 && t !== 32) break;
		--n;
	}
	return t === 0 && n === e.length ? e : e.slice(t, n);
}
var Ve = /* @__PURE__ */ RegExp("[\\u0000-\\u0008\\u000a-\\u001f\\u007f]+", "g"), He = /* @__PURE__ */ RegExp("[^\\u0009\\u0020-\\u007e\\u0080-\\u00ff]+", "g");
function Ue(e, t) {
	return z.isArray(e) ? e.map((e) => Ue(e, t)) : Be(String(e).replace(t, ""));
}
var We = (e) => Ue(e, Ve), Ge = (e) => Ue(e, He);
function Ke(e) {
	let t = Object.create(null);
	return z.forEach(e.toJSON(), (e, n) => {
		t[n] = Ge(e);
	}), t;
}
// node_modules/axios/lib/core/AxiosHeaders.js
var qe = Symbol("internals");
function Je(e) {
	return e && String(e).trim().toLowerCase();
}
function Ye(e) {
	return e === !1 || e == null ? e : z.isArray(e) ? e.map(Ye) : We(String(e));
}
function Xe(e) {
	let t = Object.create(null), n = /([^\s,;=]+)\s*(?:=\s*([^,;]+))?/g, r;
	for (; r = n.exec(e);) t[r[1]] = r[2];
	return t;
}
var Ze = /^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$/;
function Qe(e) {
	let t = 0, n = e.length;
	for (; t < n;) {
		let n = e.charCodeAt(t);
		if (n !== 9 && n !== 32) break;
		t += 1;
	}
	for (; n > t;) {
		let t = e.charCodeAt(n - 1);
		if (t !== 9 && t !== 32) break;
		--n;
	}
	return t === 0 && n === e.length ? e : e.slice(t, n);
}
function $e(e) {
	let t = e.length - 1;
	if (t < 1 || e.charCodeAt(0) !== 34 || e.charCodeAt(t) !== 34) return e;
	let n = "";
	for (let r = 1; r < t; r++) {
		let i = e.charCodeAt(r);
		if (i === 34 || i === 92 && (r += 1, r >= t)) return e;
		n += e[r];
	}
	return n;
}
function et(e) {
	let t = Object.create(null), n = String(e), r = 0, i = !1, a = !1;
	function o(e) {
		let i = Qe(n.slice(r, e)), a = i.indexOf("=");
		if (a < 1) return;
		let o = Qe(i.slice(0, a));
		if (!Ze.test(o)) return;
		let s = o.toLowerCase();
		if (s === "__proto__" || s === "constructor" || s === "prototype") return;
		let c = Qe(i.slice(a + 1));
		t[s] = $e(c);
	}
	for (let e = 0; e < n.length; e++) {
		let t = n.charCodeAt(e);
		i ? a ? a = !1 : t === 92 ? a = !0 : t === 34 && (i = !1) : t === 34 ? i = !0 : (t === 44 || t === 59) && (o(e), r = e + 1);
	}
	return o(n.length), t;
}
var tt = (e) => /^[-_a-zA-Z0-9^`|~,!#$%&'*+.]+$/.test(e.trim()), nt = "__Proto__", rt = (e) => e === "__proto__" ? nt : e;
function it(e, t, n, r, i) {
	if (z.isFunction(r)) return r.call(e, t, n);
	if (i && (t = n), z.isString(t)) {
		if (z.isString(r)) return t.indexOf(r) !== -1;
		if (z.isRegExp(r)) return r.test(t);
	}
}
function at(e) {
	return e.trim().toLowerCase().replace(/([a-z\d])(\w*)/g, (e, t, n) => t.toUpperCase() + n);
}
function ot(e, t) {
	let n = z.toCamelCase(" " + t);
	[
		"get",
		"set",
		"has"
	].forEach((r) => {
		Object.defineProperty(e, r + n, {
			__proto__: null,
			value: function(e, n, i) {
				return this[r].call(this, t, e, n, i);
			},
			configurable: !0
		});
	});
}
var B = class {
	constructor(e) {
		e && this.set(e);
	}
	set(e, t, n) {
		let r = this;
		function i(e, t, n) {
			let i = Je(t);
			if (!i) return;
			let a = z.findKey(r, i);
			(!a || r[a] === void 0 || n === !0 || n === void 0 && r[a] !== !1) && (r[rt(a || t)] = Ye(e));
		}
		let a = (e, t) => z.forEach(e, (e, n) => i(e, n, t));
		if (z.isPlainObject(e) || e instanceof this.constructor) a(e, t);
		else if (z.isString(e) && (e = e.trim()) && !tt(e)) a(ze(e), t);
		else if (z.isObject(e) && z.isSafeIterable(e)) {
			let n = Object.create(null), r, i;
			for (let t of e) {
				if (!z.isArray(t)) throw TypeError("Object iterator must return a key-value pair");
				i = t[0], z.hasOwnProp(n, i) ? (r = n[i], n[i] = z.isArray(r) ? [...r, t[1]] : [r, t[1]]) : n[i] = t[1];
			}
			a(n, t);
		} else e != null && i(t, e, n);
		return this;
	}
	get(e, t) {
		if (e = Je(e), e) {
			let n = z.findKey(this, e);
			if (n) {
				let e = this[n];
				if (!t) return e;
				if (t === !0) return Xe(e);
				if (z.isFunction(t)) return t.call(this, e, n);
				if (z.isRegExp(t)) return t.exec(e);
				throw TypeError("parser must be boolean|regexp|function");
			}
		}
	}
	has(e, t) {
		if (e = Je(e), e) {
			let n = z.findKey(this, e);
			return !(!n || this[n] === void 0 || t && !it(this, this[n], n, t));
		}
		return !1;
	}
	delete(e, t) {
		let n = this, r = !1;
		function i(e) {
			if (e = Je(e), e) {
				let i = z.findKey(n, e);
				i && (!t || it(n, n[i], i, t)) && (delete n[i], r = !0);
			}
		}
		return z.isArray(e) ? e.forEach(i) : i(e), r;
	}
	clear(e) {
		let t = Object.keys(this), n = t.length, r = !1;
		for (; n--;) {
			let i = t[n];
			(!e || it(this, this[i], i, e, !0)) && (delete this[i], r = !0);
		}
		return r;
	}
	normalize(e) {
		let t = this, n = Object.create(null);
		return z.forEach(this, (r, i) => {
			let a = z.findKey(n, i);
			if (a) {
				t[a] = Ye(r), delete t[i];
				return;
			}
			let o = rt(e ? at(i) : String(i).trim());
			o !== i && delete t[i], t[o] = Ye(r), n[o] = !0;
		}), this;
	}
	concat(...e) {
		return this.constructor.concat(this, ...e);
	}
	toJSON(e) {
		let t = Object.create(null);
		return z.forEach(this, (n, r) => {
			n != null && n !== !1 && (t[r] = e && z.isArray(n) ? n.join(", ") : n);
		}), t;
	}
	[Symbol.iterator]() {
		return Object.entries(this.toJSON())[Symbol.iterator]();
	}
	toString() {
		return Object.entries(this.toJSON()).map(([e, t]) => e + ": " + t).join("\n");
	}
	getSetCookie() {
		let e = this.get("set-cookie");
		return z.isArray(e) ? e : e == null || e === !1 ? [] : [e];
	}
	get [Symbol.toStringTag]() {
		return "AxiosHeaders";
	}
	static from(e) {
		return e instanceof this ? e : new this(e);
	}
	static parseParameters(e) {
		return et(e);
	}
	static concat(e, ...t) {
		let n = new this(e);
		return t.forEach((e) => n.set(e)), n;
	}
	static accessor(e) {
		let t = (this[qe] = this[qe] = { accessors: {} }).accessors, n = this.prototype;
		function r(e) {
			let r = Je(e);
			t[r] || (ot(n, e), t[r] = !0);
		}
		return z.isArray(e) ? e.forEach(r) : r(e), this;
	}
};
B.accessor([
	"Content-Type",
	"Content-Length",
	"Content-Encoding",
	"Accept",
	"Accept-Encoding",
	"User-Agent",
	"Authorization"
]), z.reduceDescriptors(B.prototype, ({ value: e }, t) => {
	let n = t[0].toUpperCase() + t.slice(1);
	return {
		get: () => e,
		set(e) {
			this[n] = e;
		}
	};
}), z.freezeMethods(B);
// node_modules/axios/lib/core/AxiosError.js
var V = "[REDACTED ****]", st = ["httpAgent", "httpsAgent"], ct = 100;
function lt(e) {
	if (z.hasOwnProp(e, "toJSON")) return !0;
	let t = /* @__PURE__ */ new Set([e]), n = Object.getPrototypeOf(e);
	for (; n && n !== Object.prototype && n !== Array.prototype && !t.has(n);) {
		if (z.hasOwnProp(n, "toJSON")) return !0;
		t.add(n), n = Object.getPrototypeOf(n);
	}
	return !1;
}
function ut(e) {
	if (!z.isObject(e)) return !1;
	try {
		return !(z.isPlainObject(e) || z.isArray(e) || lt(e) || z.isDate(e) || z.isRegExp(e) || z.isURLSearchParams(e));
	} catch {
		return !0;
	}
}
function dt(e, t, n) {
	let r = /* @__PURE__ */ new Set(), i = e;
	for (; i && !r.has(i);) {
		r.add(i);
		let e = Object.getOwnPropertyDescriptor(i, t);
		if (e) return "value" in e ? e.value : void 0;
		if (!n) return;
		i = Object.getPrototypeOf(i);
	}
}
function ft(e) {
	try {
		return z.isObject(dt(e, "sockets")) && z.isObject(dt(e, "freeSockets")) && z.isObject(dt(e, "requests")) && z.isFunction(dt(e, "addRequest", !0)) && !z.isPlainObject(e) && !lt(e);
	} catch {
		return !1;
	}
}
function pt(e) {
	let t;
	try {
		let n = e.constructor;
		t = n && n.name;
	} catch {}
	return `[${typeof t == "string" && t.length > 0 && t.length <= ct ? t : "Agent"}]`;
}
function mt(e) {
	let t = /* @__PURE__ */ new Set();
	if (z.isObject(e)) for (let n of st) {
		let r;
		try {
			r = Object.getOwnPropertyDescriptor(e, n);
		} catch {
			continue;
		}
		r && "value" in r && ut(r.value) && t.add(r.value);
	}
	return (e, n) => z.isObject(e) && (t.has(e) || st.includes(n) && ut(e) || ft(e)) ? pt(e) : e;
}
function ht(e, t, n) {
	let r = new Set(t.map((e) => String(e).toLowerCase())), i = [], a = (e) => {
		if (typeof e != "object" || !e || z.isBuffer(e)) return e;
		if (i.indexOf(e) !== -1) return;
		e instanceof B && (e = e.toJSON()), i.push(e);
		let t;
		if (z.isArray(e)) t = [], e.forEach((e, r) => {
			let i = a(n(e, r));
			z.isUndefined(i) || (t[r] = i);
		});
		else {
			if (!z.isPlainObject(e) && lt(e)) return i.pop(), e;
			t = Object.create(null);
			for (let i of Object.keys(e)) {
				let o = r.has(i.toLowerCase()) ? V : a(n(e[i], i));
				z.isUndefined(o) || (t[i] = o);
			}
		}
		return i.pop(), t;
	};
	return a(e);
}
function gt(e) {
	return e instanceof H ? !0 : !(e instanceof Error) && Object.prototype.toString.call(e) !== "[object Error]" ? !1 : z.hasOwnProp(e, "isAxiosError") && e.isAxiosError === !0;
}
function _t(e) {
	return e === "__proto__" || e === "constructor" || e === "prototype";
}
var vt = 100;
function yt(e) {
	return z.isArrayBuffer(e) || z.isArrayBufferView(e) || z.isBlob(e) || z.isFile(e);
}
function bt(e) {
	let t = Array(e);
	return Object.defineProperty(t, "toJSON", {
		__proto__: null,
		value: void 0
	}), t;
}
function xt(e, t, n) {
	Object.defineProperty(e, t, {
		__proto__: null,
		value: n,
		writable: !0,
		enumerable: !0,
		configurable: !0
	});
}
var St = typeof Set < "u" ? Set.prototype.values : null, Ct = {
	"[object Number]": Number.prototype.valueOf,
	"[object String]": String.prototype.valueOf,
	"[object Boolean]": Boolean.prototype.valueOf
};
z.isFunction(z.global.BigInt) && (Ct["[object BigInt]"] = z.global.BigInt.prototype.valueOf);
function wt(e) {
	let t = Ct[Object.prototype.toString.call(e)];
	if (t) try {
		return { value: t.call(e) };
	} catch {
		return;
	}
}
function Tt(e, t, n) {
	let r = new Set((n || []).map((e) => String(e).toLowerCase())), i = /* @__PURE__ */ new Set(), a = (e, t, n, o) => {
		if (typeof e == "bigint") return e.toString();
		if (typeof e == "function" || typeof e == "symbol") return;
		if (typeof e != "object" || !e) return e;
		if (n > vt || yt(e) || z.isStream(e) || z.isReadableStream(e) || gt(e) || i.has(e)) return;
		let s;
		if (!o && lt(e)) try {
			s = e.toJSON;
		} catch {
			return;
		}
		if (z.isFunction(s)) {
			let r;
			try {
				r = s.call(e, t);
			} catch {
				return;
			}
			if (r !== e) {
				i.add(e);
				let o = a(r, t, n, !0);
				return i.delete(e), o;
			}
		}
		let c = wt(e);
		if (c) return a(c.value, t, n, !0);
		let l;
		if (St && (e instanceof Set || Object.prototype.toString.call(e) === "[object Set]")) try {
			l = St.call(e);
		} catch {}
		i.add(e);
		let u = (e, t) => {
			let i = String(t);
			if (r.has(i)) return V;
			let o = a(e, i, n + 1, !1);
			return z.isUndefined(o) ? null : o;
		}, d;
		if (l) {
			d = bt(0);
			for (let e of l) xt(d, d.length, u(e, d.length));
		} else if (z.isArray(e)) {
			d = bt(e.length);
			for (let t = 0; t < d.length; t++) xt(d, t, z.hasOwnProp(e, t) ? u(e[t], t) : null);
		} else {
			d = Object.create(null);
			for (let [t, i] of Object.entries(e)) {
				if (_t(t)) continue;
				let e = r.has(t.toLowerCase()) ? V : a(i, t, n + 1, !1);
				z.isUndefined(e) || (d[t] = e);
			}
		}
		return i.delete(e), d;
	};
	try {
		return a(e, t, 0, !1);
	} catch {
		return;
	}
}
function Et(e, t) {
	if (!e || typeof e != "object") return;
	let n = z.isArray(t) ? t : [], r = new Set(n.map((e) => String(e).toLowerCase())), i = Object.create(null);
	if (z.hasOwnProp(e, "status") && (i.status = e.status), z.hasOwnProp(e, "statusText") && (i.statusText = r.has("statustext") ? V : e.statusText), z.hasOwnProp(e, "headers") && e.headers != null) {
		if (r.has("headers")) i.headers = V;
		else {
			let t = Tt(e.headers, "headers", n);
			z.isUndefined(t) || (i.headers = t);
		}
	}
	if (z.hasOwnProp(e, "data")) {
		if (r.has("data")) i.data = V;
		else {
			let t = Tt(e.data, "data", n);
			z.isUndefined(t) || (i.data = t);
		}
	}
	return i;
}
function Dt(e) {
	try {
		return String(e);
	} catch {
		return "";
	}
}
function Ot(e) {
	return e.errors.map((e) => {
		try {
			return e && e.message ? Dt(e.message) : Dt(e);
		} catch {
			return "";
		}
	}).filter(Boolean).join("; ") || e.name || "AggregateError";
}
var kt = "\nCaused by: ", At = Symbol("causeStack");
function jt(e, t) {
	let n = z.hasOwnProp(e, At) && e[At];
	return n && t.endsWith(n) ? t.length - n.length : -1;
}
function Mt(e, t) {
	try {
		let n = t && t.stack;
		if (typeof n != "string" || !n) return;
		let r = e.stack;
		if (typeof r != "string" || !r) return;
		let i = kt + n;
		e.stack = r + i, Object.defineProperty(e, At, {
			__proto__: null,
			value: i
		});
	} catch {}
}
var H = class e extends Error {
	static from(t, n, r, i, a, o) {
		let s = t.message;
		!s && z.isArray(t.errors) && t.errors.length && (s = Ot(t));
		let c = new e(s, n || t.code, r, i, a);
		return Object.defineProperty(c, "cause", {
			__proto__: null,
			value: t,
			writable: !0,
			enumerable: !1,
			configurable: !0
		}), c.name = t.name, Mt(c, t), t.status != null && c.status == null && (c.status = t.status), o && Object.assign(c, o), c;
	}
	constructor(e, t, n, r, i) {
		super(e), Object.defineProperty(this, "message", {
			__proto__: null,
			value: e,
			enumerable: !0,
			writable: !0,
			configurable: !0
		}), this.name = "AxiosError", this.isAxiosError = !0, t && (this.code = t), n && (this.config = n), r && (this.request = r), i && (this.response = i, this.status = i.status);
	}
	toJSON() {
		let e = this.config, t = e && z.hasOwnProp(e, "redact") ? e.redact : void 0, n = mt(e), r = z.isArray(t) && t.length > 0 ? ht(e, t, n) : z.toJSONObject(e, n), i = e && z.hasOwnProp(e, "serializeErrorResponse") && e.serializeErrorResponse === !0, a = {
			message: this.message,
			name: this.name,
			description: this.description,
			number: this.number,
			fileName: this.fileName,
			lineNumber: this.lineNumber,
			columnNumber: this.columnNumber,
			stack: this.stack,
			config: r,
			code: this.code,
			status: this.status
		};
		if (i) {
			let e;
			try {
				let n = this.response;
				e = n ? Et(n, t) : void 0;
			} catch {
				e = void 0;
			}
			e !== void 0 && (a.response = e);
		}
		return a;
	}
};
H.ERR_BAD_OPTION_VALUE = "ERR_BAD_OPTION_VALUE", H.ERR_BAD_OPTION = "ERR_BAD_OPTION", H.ECONNABORTED = "ECONNABORTED", H.ETIMEDOUT = "ETIMEDOUT", H.ECONNREFUSED = "ECONNREFUSED", H.ERR_NETWORK = "ERR_NETWORK", H.ERR_FR_TOO_MANY_REDIRECTS = "ERR_FR_TOO_MANY_REDIRECTS", H.ERR_DEPRECATED = "ERR_DEPRECATED", H.ERR_BAD_RESPONSE = "ERR_BAD_RESPONSE", H.ERR_BAD_REQUEST = "ERR_BAD_REQUEST", H.ERR_CANCELED = "ERR_CANCELED", H.ERR_NOT_SUPPORT = "ERR_NOT_SUPPORT", H.ERR_INVALID_URL = "ERR_INVALID_URL", H.ERR_FORM_DATA_DEPTH_EXCEEDED = "ERR_FORM_DATA_DEPTH_EXCEEDED";
function Nt(e) {
	return z.isPlainObject(e) || z.isArray(e);
}
function Pt(e) {
	return z.endsWith(e, "[]") ? e.slice(0, -2) : e;
}
function Ft(e, t, n) {
	return e ? e.concat(t).map(function(e, t) {
		return e = Pt(e), !n && t ? "[" + e + "]" : e;
	}).join(n ? "." : "") : t;
}
function It(e) {
	return z.isArray(e) && !e.some(Nt);
}
var Lt = z.toFlatObject(z, {}, null, function(e) {
	return /^is[A-Z]/.test(e);
});
function Rt(e, t, n) {
	if (!z.isObject(e)) throw TypeError("target must be an object");
	t ||= new FormData();
	let r = (e, t) => {
		let r = z.getSafeProp(n, e);
		return z.isUndefined(r) ? t : r;
	}, i = r("metaTokens", !0), a = r("visitor") || h, o = r("dots", !1), s = r("indexes", !1), c = r("Blob") || typeof Blob < "u" && Blob, l = r("maxDepth", 100), u = c && z.isSpecCompliantForm(t), d = [];
	if (!z.isFunction(a)) throw TypeError("visitor must be a function");
	function f(e) {
		if (e === null) return "";
		if (z.isDate(e)) return e.toISOString();
		if (z.isBoolean(e)) return e.toString();
		if (!u && z.isBlob(e)) throw new H("Blob is not supported. Use a Buffer instead.");
		if (z.isArrayBuffer(e) || z.isTypedArray(e)) {
			if (u && typeof c == "function") return new c([e]);
			throw new H("Blob is not supported. Use a Buffer instead.", H.ERR_NOT_SUPPORT);
		}
		return e;
	}
	function p(e) {
		if (e > l) throw new H("Object is too deeply nested (" + e + " levels). Max depth: " + l, H.ERR_FORM_DATA_DEPTH_EXCEEDED);
	}
	function m(e, t) {
		if (l === Infinity) return JSON.stringify(e);
		let n = [];
		return JSON.stringify(e, function(e, r) {
			if (!z.isObject(r)) return r;
			for (; n.length && n[n.length - 1] !== this;) n.pop();
			return n.push(r), p(t + n.length - 1), r;
		});
	}
	function h(e, n, r) {
		let a = e;
		if (z.isReactNative(t) && z.isReactNativeBlob(e)) return t.append(Ft(r, n, o), f(e)), !1;
		if (e && !r && typeof e == "object") {
			if (z.endsWith(n, "{}")) n = i ? n : n.slice(0, -2), e = m(e, 1);
			else if (z.isArray(e) && It(e) || (z.isFileList(e) || z.endsWith(n, "[]")) && (a = z.toArray(e))) return n = Pt(n), a.forEach(function(e, r) {
				!(z.isUndefined(e) || e === null) && t.append(s === !0 ? Ft([n], r, o) : s === null ? n : n + "[]", f(e));
			}), !1;
		}
		return Nt(e) ? !0 : (t.append(Ft(r, n, o), f(e)), !1);
	}
	let g = Object.assign(Lt, {
		defaultVisitor: h,
		convertValue: f,
		isVisitable: Nt
	});
	function _(e, n, r = 0) {
		if (!z.isUndefined(e)) {
			if (p(r), d.indexOf(e) !== -1) throw Error("Circular reference detected in " + n.join("."));
			d.push(e), z.forEach(e, function(e, i) {
				(!(z.isUndefined(e) || e === null) && a.call(t, e, z.isString(i) ? i.trim() : i, n, g)) === !0 && _(e, n ? n.concat(i) : [i], r + 1);
			}), d.pop();
		}
	}
	if (!z.isObject(e)) throw TypeError("data must be an object");
	return _(e), t;
}
// node_modules/axios/lib/helpers/AxiosURLSearchParams.js
function zt(e) {
	let t = {
		"!": "%21",
		"'": "%27",
		"(": "%28",
		")": "%29",
		"~": "%7E",
		"%20": "+"
	};
	return encodeURIComponent(e).replace(/[!'()~]|%20/g, function(e) {
		return t[e];
	});
}
function Bt(e, t) {
	this._pairs = [], e && Rt(e, this, t);
}
var Vt = Bt.prototype;
Vt.append = function(e, t) {
	this._pairs.push([e, t]);
}, Vt.toString = function(e) {
	let t = e ? (t) => e.call(this, t, zt) : zt;
	return this._pairs.map(function(e) {
		return t(e[0]) + "=" + t(e[1]);
	}, "").join("&");
};
// node_modules/axios/lib/helpers/buildURL.js
function Ht(e) {
	return encodeURIComponent(e).replace(/%3A/gi, ":").replace(/%24/g, "$").replace(/%2C/gi, ",").replace(/%20/g, "+");
}
function Ut(e, t, n) {
	if (!t) return e;
	e ||= "";
	let r = z.isFunction(n) ? { serialize: n } : n, i = z.getSafeProp(r, "encode") || Ht, a = z.getSafeProp(r, "serialize"), o;
	if (o = a ? a(t, r) : z.isURLSearchParams(t) ? t.toString() : new Bt(t, r).toString(i), o) {
		let t = e.indexOf("#");
		t !== -1 && (e = e.slice(0, t)), e += (e.indexOf("?") === -1 ? "?" : "&") + o;
	}
	return e;
}
// node_modules/axios/lib/core/InterceptorManager.js
var Wt = Symbol("internals");
function Gt(e) {
	return e ? e.length : 0;
}
function Kt(e) {
	if (e) for (; e.length && e[e.length - 1] === null;) e.pop();
}
function qt(e) {
	return typeof e == "string" && e !== "" && String(Number(e)) === e ? Number(e) : e;
}
function Jt(e, t) {
	let n = e.handlers, r = Gt(n);
	n === t.handlersRef ? r !== t.handlersLength && (r ? t.handlerEntries.forEach(function(e, r) {
		n[e.index] !== e.handler && t.handlerEntries.delete(r);
	}) : t.handlerEntries.clear()) : (t.handlersRef = n, t.handlerEntries.clear()), t.handlersLength = r;
}
var Yt = class {
	constructor() {
		this.handlers = [], this[Wt] = {
			handlersRef: this.handlers,
			handlersLength: this.handlers.length,
			handlerEntries: /* @__PURE__ */ new Map(),
			iterationDepth: 0,
			nextId: 0
		};
	}
	use(e, t, n) {
		let r = {
			fulfilled: e,
			rejected: t,
			synchronous: n && z.hasOwnInPrototypeChain(n, "synchronous") ? n.synchronous : !1,
			runWhen: n && z.hasOwnInPrototypeChain(n, "runWhen") ? n.runWhen : null
		}, i = this[Wt];
		this.handlers ??= [], Jt(this, i);
		let a = i.nextId++;
		return this.handlers.push(r), i.handlerEntries.set(a, {
			handler: r,
			index: this.handlers.length - 1
		}), i.handlersLength = this.handlers.length, a;
	}
	eject(e) {
		let t = this[Wt];
		Jt(this, t);
		let n = qt(e), r = t.handlerEntries.get(n);
		if (r) {
			if (t.handlerEntries.delete(n), this.handlers[r.index] !== r.handler) return;
			this.handlers[r.index] = null, t.iterationDepth || (Kt(this.handlers), t.handlersLength = this.handlers.length);
		}
	}
	clear() {
		this.handlers && (this.handlers = [], Jt(this, this[Wt]));
	}
	forEach(e) {
		let t = this[Wt];
		Jt(this, t), t.iterationDepth++;
		try {
			z.forEach(this.handlers, function(t) {
				t !== null && e(t);
			});
		} finally {
			--t.iterationDepth || (Jt(this, t), Kt(this.handlers), t.handlersLength = Gt(this.handlers));
		}
	}
}, Xt = {
	silentJSONParsing: !0,
	forcedJSONParsing: !0,
	clarifyTimeoutError: !1,
	legacyInterceptorReqResOrdering: !0,
	advertiseZstdAcceptEncoding: !1,
	validateStatusUndefinedResolves: !0,
	encodeBasicAuthUsername: !1
}, Zt = {
	isBrowser: !0,
	classes: {
		URLSearchParams: typeof URLSearchParams < "u" ? URLSearchParams : Bt,
		FormData: typeof FormData < "u" ? FormData : null,
		Blob: typeof Blob < "u" ? Blob : null
	},
	protocols: [
		"http",
		"https",
		"file",
		"blob",
		"url",
		"data"
	]
}, Qt = /* @__PURE__ */ t({
	hasBrowserEnv: () => $t,
	hasStandardBrowserEnv: () => tn,
	hasStandardBrowserWebWorkerEnv: () => nn,
	navigator: () => en,
	origin: () => rn
}), $t = typeof window < "u" && typeof document < "u", en = typeof navigator == "object" && navigator || void 0, tn = $t && (!en || [
	"ReactNative",
	"NativeScript",
	"NS"
].indexOf(en.product) < 0), nn = typeof WorkerGlobalScope < "u" && self instanceof WorkerGlobalScope && typeof self.importScripts == "function", rn = $t && window.location.href || "http://localhost", U = {
	...Qt,
	...Zt
};
// node_modules/axios/lib/helpers/toURLEncodedForm.js
function an(e, t) {
	return Rt(e, new U.classes.URLSearchParams(), {
		visitor: function(e, t, n, r) {
			return U.isNode && z.isBuffer(e) ? (this.append(t, e.toString("base64")), !1) : r.defaultVisitor.apply(this, arguments);
		},
		...t
	});
}
// node_modules/axios/lib/helpers/formDataToJSON.js
var on = 100;
function sn(e) {
	if (e > on) throw new H("FormData field is too deeply nested (" + e + " levels). Max depth: " + on, H.ERR_FORM_DATA_DEPTH_EXCEEDED);
}
function cn(e) {
	let t = [], n = /[^.[\]]+|\[([^.[\]]*)]/g, r;
	for (; (r = n.exec(e)) !== null;) sn(t.length), t.push(r[0] === "[]" ? "" : r[1] || r[0]);
	return t;
}
function ln(e) {
	let t = {}, n = Object.keys(e), r, i = n.length, a;
	for (r = 0; r < i; r++) a = n[r], t[a] = e[a];
	return t;
}
function un(e) {
	if (!z.isArray(e)) return e;
	let t = Object.keys(e);
	return t.length !== e.length || t.some((e, t) => e !== String(t)) ? ln(e) : e;
}
function dn(e) {
	let t = [e];
	for (; t.length;) {
		let e = t.pop();
		Object.keys(e).forEach((n) => {
			let r = e[n] = un(e[n]);
			(z.isArray(r) || z.isPlainObject(r)) && t.push(r);
		});
	}
	return e;
}
function fn(e) {
	function t(e, n, r, i) {
		sn(i);
		let a = e[i++];
		if (a === "__proto__") return !0;
		let o = Number.isFinite(+a), s = i >= e.length;
		return a = !a && z.isArray(r) ? r.length : a, s ? (z.hasOwnProp(r, a) ? (r[a] = un(r[a]), r[a] = z.isArray(r[a]) ? r[a].concat(n) : [r[a], n]) : r[a] = n, !o) : (z.hasOwnProp(r, a) && z.isObject(r[a]) || (r[a] = []), t(e, n, r[a], i) && z.isArray(r[a]) && (r[a] = ln(r[a])), !o);
	}
	if (z.isFormData(e) && z.isFunction(e.entries)) {
		let n = {};
		return z.forEachEntry(e, (e, r) => {
			t(cn(e), r, n, 0);
		}), dn(n);
	}
	return null;
}
// node_modules/axios/lib/core/methodList.js
var pn = Object.freeze([
	"get",
	"delete",
	"head",
	"options",
	"post",
	"put",
	"patch",
	"purge",
	"link",
	"unlink",
	"query"
]), W = (e, t) => e != null && z.hasOwnProp(e, t) ? e[t] : void 0;
function mn(e, t, n) {
	if (z.isString(e)) try {
		return (t || JSON.parse)(e), z.trim(e);
	} catch (e) {
		if (e.name !== "SyntaxError") throw e;
	}
	return (n || JSON.stringify)(e);
}
var G = {
	transitional: Xt,
	adapter: [
		"xhr",
		"http",
		"fetch"
	],
	transformRequest: [function(e, t) {
		let n = t.getContentType() || "", r = n.indexOf("application/json") > -1, i = z.isObject(e);
		if (i && z.isHTMLForm(e) && (e = new FormData(e)), z.isFormData(e)) return r ? JSON.stringify(fn(e)) : e;
		if (z.isArrayBuffer(e) || z.isBuffer(e) || z.isStream(e) || z.isFile(e) || z.isBlob(e) || z.isReadableStream(e)) return e;
		if (z.isArrayBufferView(e)) return e.buffer;
		if (z.isURLSearchParams(e)) return t.setContentType("application/x-www-form-urlencoded;charset=utf-8", !1), e.toString();
		let a;
		if (i) {
			let t = W(this, "formSerializer");
			if (n.indexOf("application/x-www-form-urlencoded") > -1) return an(e, t).toString();
			if ((a = z.isFileList(e)) || n.indexOf("multipart/form-data") > -1) {
				let n = W(this, "env"), r = n && n.FormData;
				return Rt(a ? { "files[]": e } : e, r && new r(), t);
			}
		}
		return i || r ? (t.setContentType("application/json", !1), mn(e)) : e;
	}],
	transformResponse: [function(e) {
		let t = W(this, "transitional") || G.transitional, n = t && t.forcedJSONParsing, r = W(this, "responseType"), i = r === "json";
		if (z.isResponse(e) || z.isReadableStream(e)) return e;
		if (e && z.isString(e) && (n && !r || i)) {
			let n = !(t && t.silentJSONParsing) && i;
			try {
				return JSON.parse(e, W(this, "parseReviver"));
			} catch (e) {
				if (n) throw e.name === "SyntaxError" ? H.from(e, H.ERR_BAD_RESPONSE, this, null, W(this, "response")) : e;
			}
		}
		return e;
	}],
	timeout: 0,
	xsrfCookieName: "XSRF-TOKEN",
	xsrfHeaderName: "X-XSRF-TOKEN",
	maxContentLength: -1,
	maxBodyLength: -1,
	env: {
		FormData: U.classes.FormData,
		Blob: U.classes.Blob
	},
	validateStatus: function(e) {
		return e >= 200 && e < 300;
	},
	headers: { common: {
		Accept: "application/json, text/plain, */*",
		"Content-Type": void 0
	} }
};
z.forEach(pn, (e) => {
	G.headers[e] = {};
});
// node_modules/axios/lib/core/transformData.js
function hn(e, t) {
	let n = this || G, r = t || n, i = B.from(r.headers), a = r.data;
	return z.forEach(e, function(e) {
		a = e.call(n, a, i.normalize(), t ? t.status : void 0);
	}), i.normalize(), a;
}
// node_modules/axios/lib/cancel/isCancel.js
function gn(e) {
	return !!(e && e.__CANCEL__);
}
// node_modules/axios/lib/cancel/CanceledError.js
var _n = class extends H {
	constructor(e, t, n) {
		super(e ?? "canceled", H.ERR_CANCELED, t, n), this.name = "CanceledError", this.__CANCEL__ = !0;
	}
};
// node_modules/axios/lib/core/settle.js
function vn(e, t, n) {
	let r = n.config.validateStatus;
	!n.status || !r || r(n.status) ? e(n) : t(new H("Request failed with status code " + n.status, n.status >= 400 && n.status < 500 ? H.ERR_BAD_REQUEST : H.ERR_BAD_RESPONSE, n.config, n.request, n));
}
// node_modules/axios/lib/helpers/normalizeURLForProtocolCheck.js
var yn = /[\t\n\r]/g;
function bn(e) {
	if (typeof e != "string") return e;
	let t = 0;
	for (; t < e.length && e.charCodeAt(t) <= 32;) t++;
	return e.slice(t).replace(yn, "");
}
// node_modules/axios/lib/helpers/parseProtocol.js
function xn(e) {
	let t = /^([-+\w]{1,25}):(?:\/\/)?/.exec(e);
	return t && t[1].toLowerCase() || "";
}
// node_modules/axios/lib/helpers/cookies.js
var Sn = (e) => {
	try {
		return decodeURIComponent(e);
	} catch {
		return e;
	}
}, Cn = U.hasStandardBrowserEnv ? {
	write(e, t, n, r, i, a, o) {
		if (typeof document > "u") return;
		let s = [`${e}=${encodeURIComponent(t)}`];
		z.isNumber(n) && s.push(`expires=${new Date(n).toUTCString()}`), z.isString(r) && s.push(`path=${r}`), z.isString(i) && s.push(`domain=${i}`), a === !0 && s.push("secure"), z.isString(o) && s.push(`SameSite=${o}`), document.cookie = s.join("; ");
	},
	read(e) {
		if (typeof document > "u") return null;
		let t = document.cookie;
		if (!t) return null;
		let n = t.split(";");
		for (let t = 0; t < n.length; t++) {
			let r = n[t].replace(/^\s+/, ""), i = r.indexOf("=");
			if (i !== -1 && r.slice(0, i) === e) return Sn(r.slice(i + 1));
		}
		return null;
	},
	async readAsync(e) {
		try {
			let t = typeof window < "u" && window.cookieStore;
			if (t && z.isFunction(t.get)) {
				let n = await t.get(e);
				return n ? Sn(n.value) : null;
			}
		} catch {}
		return this.read(e);
	},
	remove(e) {
		this.write(e, "", Date.now() - 864e5, "/");
	}
} : {
	write() {},
	read() {
		return null;
	},
	async readAsync() {
		return null;
	},
	remove() {}
};
// node_modules/axios/lib/helpers/speedometer.js
function wn(e, t) {
	e ||= 10;
	let n = Array(e), r = Array(e), i = 0, a = 0, o;
	return t = t === void 0 ? 1e3 : t, function(s) {
		let c = Date.now(), l = r[a];
		o ||= c, n[i] = s, r[i] = c;
		let u = a, d = 0;
		for (; u !== i;) d += n[u++], u %= e;
		if (i = (i + 1) % e, i === a && (a = (a + 1) % e), c - o < t) return;
		let f = l && c - l;
		return f ? Math.round(d * 1e3 / f) : void 0;
	};
}
// node_modules/axios/lib/helpers/throttle.js
function Tn(e, t) {
	let n = 0, r = 1e3 / t, i, a, o = (t, r = Date.now()) => {
		n = r, i = null, a &&= (clearTimeout(a), null), e(...t);
	};
	return [
		(...e) => {
			let t = Date.now(), s = t - n;
			s >= r ? o(e, t) : (i = e, a ||= setTimeout(() => {
				a = null, o(i);
			}, r - s));
		},
		() => i && o(i),
		(...e) => o(e)
	];
}
// node_modules/axios/lib/helpers/progressEventReducer.js
var En = (e, t, n = 3) => {
	let r = 0, i = wn(50, 250);
	return Tn((n) => {
		if (!n || !z.isNumber(n.loaded)) return;
		let a = n.loaded, o = n.lengthComputable ? n.total : void 0, s = Math.max(0, o == null ? a : Math.min(a, o)), c = Math.max(0, s - r), l = i(c);
		r = Math.max(r, s), e({
			loaded: s,
			total: o,
			progress: o ? s / o : void 0,
			bytes: c,
			rate: l || void 0,
			estimated: l && o ? (o - s) / l : void 0,
			event: n,
			lengthComputable: o != null,
			[t ? "download" : "upload"]: !0
		});
	}, n);
}, Dn = (e, t) => {
	let n = e != null;
	return [(r) => t[0]({
		lengthComputable: n,
		total: e,
		loaded: r
	}), t[1]];
}, On = (e, t = z.asap) => (...n) => t(() => e(...n)), kn = U.hasStandardBrowserEnv ? ((e) => (t) => (t = new URL(t, document.baseURI || U.origin), e.protocol === t.protocol && e.host === t.host && e.port === t.port))(new URL(U.origin)) : () => !0;
// node_modules/axios/lib/helpers/isAbsoluteURL.js
function An(e) {
	return typeof e == "string" && /^([a-z][a-z\d+\-.]*:)?\/\//i.test(e);
}
// node_modules/axios/lib/helpers/combineURLs.js
function jn(e, t) {
	if (!t) return e;
	let n = e.length;
	for (; n > 0 && e.charCodeAt(n - 1) === 47;) n--;
	return n === 0 ? "/" + t.replace(/^[/\\\t\n\r]+/, "") : e.slice(0, n) + "/" + t.replace(/^\/+/, "");
}
// node_modules/axios/lib/core/buildFullPath.js
var Mn = /^https?:(?!\/\/)/i;
function Nn(e) {
	return e && e.replace(/(^|&)([^=&]*=)?[^&]+/g, (e, t, n = "") => `${t}${n}${V}`);
}
function Pn(e) {
	let t = e.replace(/^(https?:\/{0,2})[^/?#]*@/i, `$1${V}@`), n = t.indexOf("#"), r = (n === -1 ? t : t.slice(0, n)).replace(/([?&][^=&#]*=)[^&#]*/g, `$1${V}`);
	return n === -1 ? r : `${r}#${Nn(t.slice(n + 1))}`;
}
function Fn(e, t) {
	if (typeof e == "string") {
		let n = bn(e);
		if (Mn.test(n)) throw new H(`Invalid URL ${JSON.stringify(Pn(n))}: missing "//" after protocol`, H.ERR_INVALID_URL, t);
	}
}
function In(e, t, n, r) {
	Fn(t, r);
	let i = !An(t);
	return e && (i || n === !1) ? (Fn(e, r), jn(e, t)) : t;
}
// node_modules/axios/lib/core/assertParamsAcyclic.js
function Ln(e) {
	let t = [{ value: e }], n = /* @__PURE__ */ new WeakSet(), r = /* @__PURE__ */ new WeakSet();
	for (; t.length;) {
		let { value: e, done: i } = t.pop();
		if (!z.isPlainObject(e) && !z.isArray(e)) continue;
		if (i) {
			n.delete(e);
			continue;
		}
		if (n.has(e)) throw new H("Circular reference detected in params", H.ERR_BAD_OPTION_VALUE);
		if (r.has(e)) continue;
		r.add(e), n.add(e), t.push({
			value: e,
			done: !0
		});
		let a = Object.keys(e);
		Object.getOwnPropertySymbols && Object.getOwnPropertyDescriptor && Object.getOwnPropertySymbols(e).forEach((t) => {
			let n = Object.getOwnPropertyDescriptor(e, t);
			n && n.enumerable && a.push(t);
		}), a.forEach((n) => {
			if (n === "__proto__" || n === "constructor" || n === "prototype") {
				let r = Object.getOwnPropertyDescriptor(e, n);
				r && z.hasOwnProp(r, "value") && t.push({ value: r.value });
			} else t.push({ value: e[n] });
		});
	}
}
// node_modules/axios/lib/core/mergeConfig.js
var { propertyIsEnumerable: Rn } = Object.prototype, zn = (e) => e instanceof B ? { ...e } : e, Bn = (e) => Object.getOwnPropertySymbols && Object.getOwnPropertyDescriptor ? Object.keys(e).concat(Object.getOwnPropertySymbols(e).filter((t) => {
	let n = Object.getOwnPropertyDescriptor(e, t);
	return n && n.enumerable;
})) : Object.keys(e), Vn = (e, t) => {
	let n = Bn(e), r = Bn(t);
	if (n.length === 0) return r;
	for (let t = 0, i = r.length; t < i; t++) Rn.call(e, r[t]) || n.push(r[t]);
	return n;
};
function Hn(e, t) {
	let n = [], r = /* @__PURE__ */ new WeakMap(), i = {};
	function a(e, t) {
		if (!z.isPlainObject(t)) return z.isArray(t) ? t.slice() : t;
		let a = z.isPlainObject(e) ? e : i, o = r.get(t);
		if (o || (o = /* @__PURE__ */ new WeakMap(), r.set(t, o)), o.has(a)) return o.get(a);
		let s = {};
		return o.set(a, s), n.push({
			base: a,
			source: t,
			result: s
		}), s;
	}
	let o = z.isUndefined(t) ? a(void 0, e) : a(e, t);
	for (; n.length;) {
		let { base: e, source: t, result: r } = n.pop(), i = new Set(Bn(e)), o = new Set(Bn(t));
		(/* @__PURE__ */ new Set([...i, ...o])).forEach((n) => {
			if (n === "__proto__" || n === "constructor" || n === "prototype") return;
			let s = o.has(n), c = s ? t[n] : void 0, l = (!s || z.isPlainObject(c)) && i.has(n) ? e[n] : void 0;
			r[n] = s ? a(l, c) : a(void 0, l);
		});
	}
	return Ln(o), o;
}
function K(e, t, n, r) {
	return z.isPlainObject(e) && z.isPlainObject(t) ? z.merge.call({ caseless: r }, e, t) : z.isPlainObject(t) ? z.merge({}, t) : z.isArray(t) ? t.slice() : t;
}
function Un(e, t, n, r) {
	if (!z.isUndefined(t)) return K(e, t, n, r);
	if (!z.isUndefined(e)) return K(void 0, e, n, r);
}
function Wn(e, t) {
	if (!z.isUndefined(t)) return K(void 0, t);
}
function q(e, t) {
	if (!z.isUndefined(t)) return K(void 0, t);
	if (!z.isUndefined(e)) return K(void 0, e);
}
function Gn(e, t, n) {
	let r = z.hasOwnProp(t, "transitional") ? t.transitional : void 0;
	if (!z.isUndefined(r)) {
		if (z.isPlainObject(r)) {
			if (z.hasOwnProp(r, n)) return r[n];
		} else return;
	}
	let i = z.hasOwnProp(e, "transitional") ? e.transitional : void 0;
	if (z.isPlainObject(i) && z.hasOwnProp(i, n)) return i[n];
}
function Kn(e, t, n, r, i) {
	if (z.hasOwnProp(i, n)) return K(e, t);
	if (z.hasOwnProp(r, n)) return K(void 0, e);
}
function qn(e, t, n) {
	return Un(zn(e), zn(t), n, !0);
}
var Jn = Object.freeze({
	__proto__: null,
	value: Object.prototype.hasOwnProperty,
	enumerable: !1,
	writable: !0,
	configurable: !0
}), Yn = {
	url: Wn,
	method: Wn,
	data: Wn,
	baseURL: q,
	transformRequest: q,
	transformResponse: q,
	params: Hn,
	paramsSerializer: q,
	timeout: q,
	timeoutErrorMessage: q,
	withCredentials: q,
	withXSRFToken: q,
	adapter: q,
	responseType: q,
	xsrfCookieName: q,
	xsrfHeaderName: q,
	onUploadProgress: q,
	onDownloadProgress: q,
	decompress: q,
	maxContentLength: q,
	maxBodyLength: q,
	beforeRedirect: q,
	transport: q,
	httpAgent: q,
	httpsAgent: q,
	cancelToken: q,
	socketPath: q,
	allowedSocketPaths: q,
	responseEncoding: q,
	validateStatus: Kn,
	headers: qn
};
function J(e, t) {
	return Zn(e, t, !1);
}
function Xn(e, t, n) {
	let r = Zn(e, t, !0);
	return r.url = n, r;
}
function Zn(e, t, n) {
	e ||= {}, t ||= {};
	let r = Object.create(null);
	Object.defineProperty(r, "hasOwnProperty", Jn);
	let i = Vn(e, t);
	for (let a = 0, o = i.length; a < o; a++) {
		let o = i[a];
		if (o === "__proto__" || o === "constructor" || o === "prototype" || n && o === "url") continue;
		let s = z.hasOwnProp(Yn, o) ? Yn[o] : Un, c = z.hasOwnProp(e, o) ? e[o] : void 0, l = z.hasOwnProp(t, o) ? t[o] : void 0, u = s === Kn ? s(c, l, o, e, t) : s(c, l, o);
		z.isUndefined(u) && s !== Kn || (r[o] = u);
	}
	return z.hasOwnProp(t, "validateStatus") && z.isUndefined(t.validateStatus) && Gn(e, t, "validateStatusUndefinedResolves") === !1 && (z.hasOwnProp(e, "validateStatus") ? r.validateStatus = K(void 0, e.validateStatus) : delete r.validateStatus), r;
}
// node_modules/axios/lib/core/setFormDataHeaders.js
var Qn = ["content-type", "content-length"];
function $n(e, t, n) {
	n === "content-only" ? Object.entries(t || {}).forEach(([t, n]) => {
		Qn.includes(t.toLowerCase()) && e.set(t, n);
	}) : e.set(t);
}
// node_modules/axios/lib/helpers/resolveConfig.js
var er = (e) => encodeURIComponent(e).replace(/%([0-9A-F]{2})/gi, (e, t) => String.fromCharCode(parseInt(t, 16))), tr = (e) => Cn.read(e);
function nr(e, t = tr) {
	let n = J({}, e), r = (e) => z.hasOwnProp(n, e) ? n[e] : void 0, i = r("data"), a = r("withXSRFToken"), o = r("xsrfHeaderName"), s = r("xsrfCookieName"), c = r("headers"), l = r("auth"), u = r("baseURL"), d = r("allowAbsoluteUrls"), f = r("url");
	if (n.headers = c = B.from(c), n.url = Ut(In(u, f, d, n), r("params"), r("paramsSerializer")), l) {
		let t = z.getSafeProp(l, "username") || "", n = z.getSafeProp(l, "password") || "", i = r("transitional"), a = i && z.hasOwnProp(i, "encodeBasicAuthUsername") && i.encodeBasicAuthUsername === !0;
		try {
			c.set("Authorization", "Basic " + btoa((a ? er(t) : t) + ":" + (n ? er(n) : "")));
		} catch (t) {
			throw H.from(t, H.ERR_BAD_OPTION_VALUE, e);
		}
	}
	if (z.isFormData(i)) {
		let e = z.getSafeProp(i, "getHeaders");
		U.hasStandardBrowserEnv || U.hasStandardBrowserWebWorkerEnv || z.isReactNative(i) ? c.setContentType(void 0) : z.isFunction(e) && $n(c, e.call(i), r("formDataHeaderPolicy"));
	}
	if (U.hasStandardBrowserEnv && (z.isFunction(a) && (a = a(n)), a === !0 || a == null && kn(n.url))) {
		let e = o && s && t(s);
		e && c.set(o, e);
	}
	return n;
}
var rr = typeof XMLHttpRequest < "u" && function(e) {
	return new Promise(function(t, n) {
		let r;
		try {
			let e = U.hasStandardBrowserEnv && typeof window < "u" && window.cookieStore;
			r = e && z.isFunction(e.get);
		} catch {}
		let i, a = nr(e, r ? (e) => (i = e, null) : void 0), o = a.data, s = B.from(a.headers).normalize(), { responseType: c, onUploadProgress: l, onDownloadProgress: u } = a, d, f, p, m, h, g, _;
		function v() {
			clearTimeout(f);
			try {
				h && h();
			} catch (e) {
				setTimeout(() => {
					throw e;
				});
			}
			try {
				g && g();
			} catch (e) {
				setTimeout(() => {
					throw e;
				});
			}
			y && (m && y.removeEventListener("progress", m), y.upload && (p && y.upload.removeEventListener("progress", p), h && y.upload.removeEventListener("loadend", h))), a.cancelToken && a.cancelToken.unsubscribe(d), a.signal && a.signal.removeEventListener("abort", d);
		}
		let y = new XMLHttpRequest();
		y.open(a.method.toUpperCase(), a.url, !0), y.timeout = a.timeout;
		function b(r) {
			if (!y) return;
			if (y.status === 0 && (xn(bn(a.url)) || xn(U.origin)) !== "file" && !(y.responseURL && y.responseURL.startsWith("file:"))) {
				n(new H("Request aborted", H.ECONNABORTED, e, y)), v(), y = null;
				return;
			}
			try {
				r ? _ && _(r) : g && g();
			} catch (e) {
				setTimeout(() => {
					throw e;
				});
			}
			if (!y) return;
			let i = B.from("getAllResponseHeaders" in y && y.getAllResponseHeaders());
			vn(function(e) {
				t(e), v();
			}, function(e) {
				n(e), v();
			}, {
				data: !c || c === "text" || c === "json" ? y.responseText : y.response,
				status: y.status,
				statusText: y.statusText,
				headers: i,
				config: e,
				request: y
			}), y = null;
		}
		if ("onloadend" in y ? y.onloadend = b : y.onreadystatechange = function() {
			y && y.readyState === 4 && (y.status !== 0 || y.responseURL && y.responseURL.startsWith("file:")) && setTimeout(b);
		}, y.onabort = function() {
			y &&= (n(new H("Request aborted", H.ECONNABORTED, e, y)), v(), null);
		}, y.onerror = function(t) {
			let r = new H(t && t.message ? t.message : "Network Error", H.ERR_NETWORK, e, y);
			r.event = t || null, n(r), v(), y = null;
		}, y.ontimeout = function() {
			if (!y) return;
			let t = a.timeout ? "timeout of " + a.timeout + "ms exceeded" : "timeout exceeded", r = a.transitional || Xt;
			a.timeoutErrorMessage && (t = a.timeoutErrorMessage), n(new H(t, r.clarifyTimeoutError ? H.ETIMEDOUT : H.ECONNABORTED, e, y)), v(), y = null;
		}, o === void 0 && s.setContentType(null), z.isUndefined(a.withCredentials) || (y.withCredentials = !!a.withCredentials), c && c !== "json" && (y.responseType = a.responseType), u && ([m, g, _] = En(u, !0), y.addEventListener("progress", m)), l && y.upload && ([p, h] = En(l), y.upload.addEventListener("progress", p), y.upload.addEventListener("loadend", h)), a.cancelToken || a.signal) {
			if (d = (t) => {
				if (!y) return;
				n(!t || t.type ? new _n(null, e, y) : t);
				let r = y;
				v(), y = null, r.abort();
			}, a.cancelToken && a.cancelToken.subscribe(d), !y) return;
			a.signal && (a.signal.aborted ? d() : a.signal.addEventListener("abort", d));
		}
		if (!y) return;
		let x = xn(a.url);
		if (x && !U.protocols.includes(x)) {
			n(new H("Unsupported protocol " + x + ":", H.ERR_BAD_REQUEST, e)), v();
			return;
		}
		let S = () => {
			y && ("setRequestHeader" in y && z.forEach(Ke(s), function(e, t) {
				y.setRequestHeader(t, e);
			}), y.send(o || null));
		};
		if (i) {
			let t = typeof performance < "u" && z.isFunction(performance.now) ? () => performance.now() : Date.now, r = y.timeout > 0 ? t() + Number(y.timeout) : void 0, o = () => {
				if (!y) return;
				let e = y;
				e.ontimeout(), e.abort();
			};
			if (r !== void 0) {
				let e = () => {
					let n = r - t();
					n > 0 ? f = setTimeout(e, Math.min(n, 2147483647)) : o();
				};
				e();
			}
			Cn.readAsync(i).then((e) => {
				if (y) {
					if (r !== void 0 && t() >= r) o();
					else {
						if (e) {
							let t = z.hasOwnProp(a, "xsrfHeaderName") && a.xsrfHeaderName;
							s.set(t, e);
						}
						S();
					}
				}
			}).catch((t) => {
				y &&= (n(H.from(t, null, e, y)), v(), null);
			});
		} else S();
	});
}, ir = (e, t) => {
	if (e = e ? e.filter(Boolean) : [], !t && !e.length) return;
	let n = new AbortController(), r = !1, i = function(e) {
		if (!r) {
			r = !0, o();
			let t = e instanceof Error ? e : this.reason;
			n.abort(t instanceof H ? t : new _n(t instanceof Error ? t.message : t));
		}
	}, a = t && setTimeout(() => {
		a = null, i(new H(`timeout of ${t}ms exceeded`, H.ETIMEDOUT));
	}, t), o = () => {
		e &&= (a && clearTimeout(a), a = null, e.forEach((e) => {
			let t = z.getSafeProp(e, "unsubscribe");
			z.isFunction(t) ? t.call(e, i) : e.removeEventListener("abort", i);
		}), null);
	};
	e.forEach((e) => {
		r || (e.aborted ? i.call(e) : e.addEventListener("abort", i, { once: !0 }));
	});
	let { signal: s } = n;
	return s.unsubscribe = () => z.asap(o), s;
}, ar = function* (e, t) {
	let n = e.byteLength;
	if (!t || n < t) {
		yield e;
		return;
	}
	let r = 0, i;
	for (; r < n;) i = r + t, yield e.slice(r, i), r = i;
}, or = async function* (e, t) {
	for await (let n of sr(e)) yield* ar(n, t);
}, sr = async function* (e) {
	if (e[Symbol.asyncIterator]) {
		yield* e;
		return;
	}
	let t = e.getReader();
	try {
		for (;;) {
			let { done: e, value: n } = await t.read();
			if (e) break;
			yield n;
		}
	} finally {
		await t.cancel();
	}
}, cr = (e, t, n, r) => {
	let i = or(e, t), a = 0, o, s = (e) => {
		o || (o = !0, r && r(e));
	};
	return new ReadableStream({
		async pull(e) {
			try {
				let { done: t, value: r } = await i.next();
				if (t) {
					s(), e.close();
					return;
				}
				let o = r.byteLength;
				n && n(a += o), e.enqueue(new Uint8Array(r));
			} catch (e) {
				throw i.return().catch(() => {}), s(e), e;
			}
		},
		cancel(e) {
			return s(e), i.return();
		}
	}, { highWaterMark: 2 });
}, lr = "\r\n", ur = (e) => String(e).replace(/\r\n|\r|\n/g, lr), dr = (e) => String(e).replace(/[\r\n"]/g, (e) => e === "\r" ? "%0D" : e === "\n" ? "%0A" : "%22"), fr = (e, t) => {
	let n = 0;
	for (let r = 0; r < e.length; r++) {
		let i = e.charCodeAt(r);
		t && (i === 13 || i === 10) ? (i === 13 && e.charCodeAt(r + 1) === 10 && r++, n += 2) : i < 128 ? n++ : i < 2048 ? n += 2 : i >= 55296 && i <= 56319 && e.charCodeAt(r + 1) >= 56320 && e.charCodeAt(r + 1) <= 57343 ? (n += 4, r++) : n += 3;
	}
	return n;
}, pr = class extends TypeError {
	constructor(e, t) {
		super(e), this.name = "FormDataError", this.reason = t;
	}
};
function mr(e, t, n, r, i) {
	if (!z.isFunction(t)) throw new pr("Blob is not supported", "blob");
	if (!z.isString(i) || !/^[A-Za-z0-9'()+_,./:=? -]{1,70}$/.test(i) || / $/.test(i)) throw new pr("Invalid multipart boundary", "boundary");
	let a = "--" + i + "--\r\n", o = a.length, s = [], c = (e) => {
		if (o + e > n) throw r();
	};
	c(0);
	for (let [t, n] of e) {
		let e = z.isString(n), r = e ? fr(n, !0) : n.size;
		if (!Number.isFinite(r) || r < 0) throw new pr("Unsupported FormData part size", "part");
		c(r + fr(t, !0) + (!e && n.name ? fr(n.name, !1) : 0) + (!e && n.type ? fr(n.type, !1) : 0));
		let a = "--" + i + "\r\nContent-Disposition: form-data; name=\"" + dr(ur(t)) + "\"";
		e || (a += "; filename=\"" + dr(z.isString(n.name) ? n.name : "blob") + "\"\r\nContent-Type: " + String(n.type || "application/octet-stream").replace(/[\r\n]/g, "")), a += "\r\n\r\n";
		let l = fr(a, !1) + r + 2;
		c(l), o += l, s.push({
			header: a,
			value: n,
			isString: e
		});
	}
	let l = [];
	for (let e of s) l.push(e.header, e.isString ? ur(e.value) : e.value, lr);
	return l.push(a), new t(l, { type: "multipart/form-data; boundary=" + i });
}
// node_modules/axios/lib/core/createMultipartBody.js
function hr(e, t, n, r, i) {
	if (!z.isFunction(t)) throw new H("Blob is not supported", H.ERR_NOT_SUPPORT);
	if (i === void 0) {
		if (z.isFunction(U.generateString)) i = "axios-" + U.generateString(36, "0123456789abcdef");
		else {
			let e = z.global.crypto;
			if (!e || !z.isFunction(e.getRandomValues)) throw new H("Random byte generation is not supported", H.ERR_NOT_SUPPORT);
			let t = /* @__PURE__ */ new Uint8Array(18);
			e.getRandomValues(t), i = "axios-" + Array.from(t, (e) => ("0" + e.toString(16)).slice(-2)).join("");
		}
	}
	try {
		return mr(e, t, n, r, i);
	} catch (e) {
		if (e instanceof pr) {
			let t = e.reason === "boundary" ? H.ERR_BAD_OPTION_VALUE : H.ERR_BAD_REQUEST;
			throw new H(e.message, t);
		}
		throw e;
	}
}
// node_modules/axios/lib/helpers/estimateDataURLDecodedBytes.js
var gr = (e) => e >= 48 && e <= 57 || e >= 65 && e <= 70 || e >= 97 && e <= 102, _r = (e, t, n) => t + 2 < n && gr(e.charCodeAt(t + 1)) && gr(e.charCodeAt(t + 2)), vr = (e) => e <= 57 ? e - 48 : (e & 223) - 55, yr = (e) => e >= 65 && e <= 90 || e >= 97 && e <= 122 || e >= 48 && e <= 57 || e === 43 || e === 47 || e === 45 || e === 95, br = (e) => e === 9 || e === 10 || e === 12 || e === 13 || e === 32, xr = (e) => {
	let t = Math.floor(e / 4), n = e % 4;
	return t * 3 + (n === 2 ? 1 : n === 3 ? 2 : 0);
}, Sr = (e) => {
	let t = e.length, n = 0;
	return t > 0 && e.charCodeAt(t - 1) === 61 && (n++, t > 1 && e.charCodeAt(t - 2) === 61 && n++), Math.floor((t - n) * 3 / 4);
}, Cr = (e) => {
	let t = e.length, n = 0, r = 0, i = !1;
	for (let a = 0; a < t; a++) {
		let o = e.charCodeAt(a);
		o === 37 && _r(e, a, t) && (o = vr(e.charCodeAt(a + 1)) * 16 + vr(e.charCodeAt(a + 2)), a += 2), br(o) || (o === 61 ? r++ : !yr(o) || r > 0 ? i = !0 : n++);
	}
	return i || r > 2 || r > 0 && (n + r) % 4 != 0 || n % 4 == 1 ? Sr(e) : xr(n);
}, wr = (e, t, n) => {
	if (!e || typeof e != "string" || !/^data:/i.test(e)) return 0;
	let r = e.indexOf(",");
	if (r < 0) return 0;
	let i = e.slice(5, r), a = e.slice(r + 1);
	if (n.test(i)) return t(a);
	let o = 0;
	for (let e = 0, t = a.length; e < t; e++) {
		let n = a.charCodeAt(e);
		if (n === 37 && _r(a, e, t)) o += 1, e += 2;
		else if (n < 128) o += 1;
		else if (n < 2048) o += 2;
		else if (n >= 55296 && n <= 56319 && e + 1 < t) {
			let t = a.charCodeAt(e + 1);
			t >= 56320 && t <= 57343 ? (o += 4, e++) : o += 3;
		} else o += 3;
	}
	return o;
};
function Tr(e) {
	let t = typeof e == "string" ? e.indexOf("#") : -1;
	return wr(t === -1 ? e : e.slice(0, t), Cr, /; *base64[\t\n\f\r ]*$/i);
}
// node_modules/axios/lib/env/data.js
var Er = "1.23.0", Dr = 65536, Or = {
	cache: "default",
	redirect: "follow",
	referrer: "about:client",
	referrerPolicy: "",
	mode: "cors",
	integrity: "",
	keepalive: !1,
	priority: "auto",
	window: null
}, { isFunction: Y } = z, kr = (e) => encodeURIComponent(e).replace(/%([0-9A-F]{2})/gi, (e, t) => String.fromCharCode(parseInt(t, 16))), Ar = (e) => {
	if (!z.isString(e)) return e;
	try {
		return decodeURIComponent(e);
	} catch {
		return e;
	}
}, jr = (e, ...t) => {
	try {
		return !!e(...t);
	} catch {
		return !1;
	}
}, Mr = (e) => {
	if (!z.isString(e) || !/^multipart\/form-data(?:\s*;|$)/i.test(e.trim())) return;
	let t = B.parseParameters(e);
	return z.hasOwnProp(t, "boundary") && t.boundary !== "" ? t.boundary : void 0;
}, Nr = (e) => {
	try {
		if (e !== null && (typeof e == "object" || typeof e == "function")) {
			let t = e.then;
			Y(t) && t.call(e, void 0, z.noop);
		}
	} catch {}
}, Pr = (e) => {
	if (e != null) try {
		let t = e.cancel;
		Y(t) && Nr(t.call(e));
	} catch {}
}, Fr = (e) => {
	let t = e.indexOf("://"), n = e;
	return t !== -1 && (n = n.slice(t + 3)), n.includes("@") || n.includes(":");
}, Ir = (e) => {
	let t = z.global !== void 0 && z.global !== null ? z.global : globalThis, { ReadableStream: n, TextEncoder: r } = t;
	e = z.merge.call({ skipUndefined: !0 }, {
		Request: t.Request,
		Response: t.Response,
		Blob: t.Blob
	}, e);
	let i = z.hasOwnProp(e, "fetch") ? e.fetch : void 0, { Request: a, Response: o, Blob: s } = e, c = i ? Y(i) : typeof fetch == "function", l = Y(a), u = Y(o);
	if (!c) return !1;
	let d = c && Y(n), f = c && (typeof r == "function" ? ((e) => (t) => e.encode(t))(new r()) : async (e) => new Uint8Array(await new a(e).arrayBuffer())), p = l && d && jr(() => {
		let e = !1, t = new a(U.origin, {
			body: new n(),
			method: "POST",
			get duplex() {
				return e = !0, "half";
			}
		}), r = t.headers.has("Content-Type");
		return t.body != null && Nr(t.body.cancel()), e && !r;
	}), m = u && d && jr(() => {
		let e = new o("").body;
		try {
			return z.isReadableStream(e);
		} finally {
			Pr(e);
		}
	}), h = Object.assign(Object.create(null), Or);
	l && !jr(() => new a(U.origin, h)) && (delete h.cache, jr(() => new a(U.origin, h)) || (h.cache = Or.cache));
	let g = { stream: m && ((e) => e.body) };
	c && [
		"text",
		"arrayBuffer",
		"blob",
		"formData",
		"stream"
	].forEach((e) => {
		!g[e] && (g[e] = (t, n) => {
			let r = t && t[e];
			if (r) return r.call(t);
			throw new H(`Response type '${e}' is not supported`, H.ERR_NOT_SUPPORT, n);
		});
	});
	let _ = async (e) => {
		if (e == null) return 0;
		if (z.isBlob(e)) return e.size;
		if (z.isArrayBufferView(e) || z.isArrayBuffer(e)) return e.byteLength;
		if (z.isURLSearchParams(e) && (e += ""), z.isString(e)) return (await f(e)).byteLength;
	}, v = async (e, t) => z.toFiniteNumber(e.getContentLength()) ?? _(t);
	return async (e) => {
		let { url: t, method: n, data: c, signal: u, cancelToken: f, timeout: y, onDownloadProgress: b, onUploadProgress: x, responseType: S, headers: C, withCredentials: ee = "same-origin", fetchOptions: w, maxContentLength: T, maxBodyLength: E, maxRedirects: te } = nr(e), D = z.isNumber(T) && T > -1, O = z.isNumber(E) && E > -1, ne = (t) => z.hasOwnProp(e, t) ? e[t] : void 0, re = i || fetch;
		S = S ? (S + "").toLowerCase() : "text";
		let k = ir([u, f && f.toAbortSignal()], y), A = null, j = k && k.unsubscribe && (() => {
			k.unsubscribe();
		}), M, N = null, ie = null, ae = () => new H("Request body larger than maxBodyLength limit", H.ERR_BAD_REQUEST, e, A);
		try {
			let i, u = ne("auth");
			u && (i = {
				username: z.getSafeProp(u, "username") || "",
				password: z.getSafeProp(u, "password") || ""
			});
			let f;
			if (Fr(t) && (f = new URL(t, U.origin), !i && (f.username || f.password) && (i = {
				username: Ar(f.username),
				password: Ar(f.password)
			}), (f.username || f.password) && (f.username = "", f.password = "", t = f.href)), i && (C.delete("authorization"), C.set("Authorization", "Basic " + btoa(kr((i.username || "") + ":" + (i.password || ""))))), D && f && f.protocol === "data:" && Tr(f.href) > T) throw new H("maxContentLength size of " + T + " exceeded", H.ERR_BAD_RESPONSE, e, A);
			let y = z.isSpecCompliantForm(c) && B.from(ne("headers")).getContentType(), oe = Mr(y);
			if (z.isSpecCompliantForm(c) && n !== "get" && n !== "head" && (O || x && p || oe !== void 0) && (c = hr(c, s, O ? E : Infinity, ae, oe), C.setContentType(oe === void 0 ? c.type : y), M = c.size), O && n !== "get" && n !== "head") {
				let e = await _(c);
				if (typeof e == "number" && isFinite(e) && (M = e, e > E)) throw ae();
			}
			let se = O && (z.isReadableStream(c) || z.isStream(c)), ce = (e, t, n) => cr(e, Dr, (e) => {
				if (O && e > E) throw N = ae();
				t && t(e);
			}, n);
			if (p && n !== "get" && n !== "head" && (x || se)) {
				if (M ??= await v(C, c), M !== 0 || se) {
					let e = new a(t, {
						method: "POST",
						body: c,
						duplex: "half"
					}), n;
					if (z.isFormData(c) && (n = e.headers.get("content-type")) && C.setContentType(n), e.body) {
						let [t, n] = x && Dn(M, En(On(x))) || [];
						c = ce(e.body, t, n);
					}
				}
			} else if (se && !l && d && n !== "get" && n !== "head") c = ce(c);
			else if (se && l && !p && n !== "get" && n !== "head") throw new H("Stream request bodies are not supported by the current fetch implementation", H.ERR_NOT_SUPPORT, e, A);
			z.isString(ee) || (ee = ee ? "include" : "omit");
			let le = l && "credentials" in a.prototype;
			z.isFormData(c) && Mr(C.getContentType()) === void 0 && C.delete("content-type"), !U.hasStandardBrowserEnv && !U.hasStandardBrowserWebWorkerEnv && C.set("User-Agent", "axios/" + Er, !1);
			let P = w == null ? w : Object.assign(Object.create(null), w);
			P && (delete P.body, delete P.headers, delete P.method, delete P.signal, delete P.duplex, delete P.credentials);
			let F = Object.assign(Object.create(null), P, {
				signal: k,
				method: n.toUpperCase(),
				headers: Ke(C.normalize()),
				body: c,
				duplex: "half",
				credentials: le ? ee : void 0
			});
			l && (z.forEach(h, (e, t) => {
				F[t] === void 0 && (F[t] = e);
			}), F.signal === void 0 && (F.signal = null), F.body === void 0 && (F.body = null)), te === 0 && (F.redirect = "manual", P && (P.redirect = "manual")), A = l && new a(t, F);
			let I = await (l ? re(A, P) : re(t, F)), L = B.from(I.headers);
			if (D) {
				let t = z.toFiniteNumber(L.getContentLength());
				if (t != null && t > T) throw new H("maxContentLength size of " + T + " exceeded", H.ERR_BAD_RESPONSE, e, A);
			}
			let ue = m && (S === "stream" || S === "response");
			if (m && I.body && (b || D || ue && j)) {
				let t = {};
				[
					"status",
					"statusText",
					"headers"
				].forEach((e) => {
					t[e] = I[e];
				});
				let n = z.toFiniteNumber(L.getContentLength()), [r, i] = b && Dn(n, En(On(b), !0)) || [], a = 0;
				I = new o(cr(I.body, Dr, (t) => {
					if (D && (a = t, a > T)) throw ie = new H("maxContentLength size of " + T + " exceeded", H.ERR_BAD_RESPONSE, e, A);
					r && r(t);
				}, () => {
					i && i(), j && j();
				}), t);
			}
			S ||= "text";
			let R = await g[z.findKey(g, S) || "text"](I, e);
			if (D && !m && !ue) {
				let t;
				if (R != null && (typeof R.byteLength == "number" ? t = R.byteLength : typeof R.size == "number" ? t = R.size : typeof R == "string" && (t = typeof r == "function" ? new r().encode(R).byteLength : R.length)), typeof t == "number" && t > T) throw new H("maxContentLength size of " + T + " exceeded", H.ERR_BAD_RESPONSE, e, A);
			}
			return !ue && j && j(), await new Promise((t, n) => {
				vn(t, n, {
					data: R,
					headers: B.from(I.headers),
					status: I.status,
					statusText: I.statusText,
					config: e,
					request: A
				});
			});
		} catch (t) {
			if (j && j(), k && k.aborted && k.reason instanceof H) {
				let n = k.reason;
				throw n.config = e, A && (n.request = A), t !== n && Object.defineProperty(n, "cause", {
					__proto__: null,
					value: t,
					writable: !0,
					enumerable: !1,
					configurable: !0
				}), n;
			}
			if (N) throw A && !N.request && (N.request = A), N;
			if (ie) throw ie;
			if (t instanceof H) throw A && !t.request && (t.request = A), t;
			if (t && t.name === "TypeError" && /Load failed|fetch/i.test(t.message)) {
				let n = new H("Network Error", H.ERR_NETWORK, e, A, t && t.response);
				throw Object.defineProperty(n, "cause", {
					__proto__: null,
					value: t.cause || t,
					writable: !0,
					enumerable: !1,
					configurable: !0
				}), n;
			}
			throw H.from(t, t && t.code, e, A, t && t.response);
		}
	};
}, Lr = /* @__PURE__ */ new Map(), Rr = /* @__PURE__ */ new WeakSet(), zr = (e) => {
	let t = Ir(e);
	return t && Rr.add(t), t;
}, Br = (e) => Rr.has(e), Vr = (e) => {
	let t = Object.create(null), n = e && z.hasOwnProp(e, "env") && e.env;
	[
		"fetch",
		"Request",
		"Response",
		"Blob"
	].forEach((e) => {
		n && z.hasOwnProp(n, e) && (t[e] = n[e]);
	});
	let { fetch: r, Request: i, Response: a, Blob: o } = t, s = [
		i,
		a,
		r,
		o
	], c = s.length, l, u, d = Lr;
	for (; c--;) l = s[c], u = d.get(l), u === void 0 && d.set(l, u = c ? /* @__PURE__ */ new Map() : zr(t)), d = u;
	return u;
};
Vr();
// node_modules/axios/lib/adapters/adapters.js
var Hr = {
	http: null,
	xhr: rr,
	fetch: { get: Vr }
};
z.forEach(Hr, (e, t) => {
	if (e) {
		try {
			Object.defineProperty(e, "name", {
				__proto__: null,
				value: t
			});
		} catch {}
		Object.defineProperty(e, "adapterName", {
			__proto__: null,
			value: t
		});
	}
});
var Ur = (e) => `- ${e}`, Wr = (e) => z.isFunction(e) || e === null || e === !1;
function Gr(e, t) {
	e = z.isArray(e) ? e : [e];
	let { length: n } = e, r, i, a = {};
	for (let o = 0; o < n; o++) {
		r = e[o];
		let n;
		if (i = r, !Wr(r) && (i = Hr[(n = String(r)).toLowerCase()], i === void 0)) throw new H(`Unknown adapter '${n}'`);
		if (i && (z.isFunction(i) || (i = i.get(t)))) break;
		a[n || "#" + o] = i;
	}
	if (!i) {
		let e = Object.entries(a).map(([e, t]) => `adapter ${e} ` + (t === !1 ? "is not supported by the environment" : "is not available in the build"));
		throw new H("There is no suitable adapter to dispatch the request " + (n ? e.length > 1 ? "since :\n" + e.map(Ur).join("\n") : " " + Ur(e[0]) : "as no adapter specified"), H.ERR_NOT_SUPPORT);
	}
	return i;
}
function Kr(e) {
	return !!e && (e === Hr.xhr || e === Hr.http || Br(e));
}
var qr = {
	getAdapter: Gr,
	isBuiltinAdapter: Kr,
	adapters: Hr
};
// node_modules/axios/lib/core/assertValidRequestUrl.js
function Jr(e, t) {
	let n = z.getSafeProp(e, "url");
	if (n != null || z.getSafeProp(e, "baseURL")) return;
	let r = t(), i = qr.adapters.http;
	if (!(i && r === i && z.getSafeProp(e, "socketPath")) && qr.isBuiltinAdapter(r)) throw new H(`Invalid URL: url cannot be ${n === null ? "null" : "undefined"} when baseURL is not set`, H.ERR_INVALID_URL, e);
}
// node_modules/axios/lib/core/dispatchRequest.js
function Yr(e) {
	if (e.cancelToken && e.cancelToken.throwIfRequested(), e.signal && e.signal.aborted) throw new _n(null, e);
}
function Xr() {
	return typeof performance < "u" && z.isFunction(performance.now) ? () => performance.now() : Date.now;
}
function Zr(e, t) {
	return Math.max(0, Math.round(e() - t));
}
function Qr(e) {
	let t = z.toSafeFlatObject(e);
	if (Yr(t), t.headers = B.from(z.getSafeProp(t, "headers")), t.data = hn.call(t, t.transformRequest), [
		"post",
		"put",
		"patch"
	].indexOf(t.method) !== -1) {
		let e = t.data;
		t.headers.setContentType(z.isBlob(e) || z.isFile(e) ? e.type || "application/octet-stream" : "application/x-www-form-urlencoded", !1);
	}
	let n = qr.getAdapter(t.adapter || G.adapter, t);
	Jr(t, () => n);
	let r = Xr(), i = r();
	return n(t).then(function(e) {
		Yr(t), e.duration = Zr(r, i), t.response = e;
		try {
			e.data = hn.call(t, t.transformResponse, e);
		} finally {
			delete t.response;
		}
		return e.headers = B.from(e.headers), e;
	}, function(e) {
		if (!gn(e) && (Yr(t), e && e.response)) {
			e.response.duration = Zr(r, i), t.response = e.response;
			try {
				e.response.data = hn.call(t, t.transformResponse, e.response);
			} finally {
				delete t.response;
			}
			e.response.headers = B.from(e.response.headers);
		}
		return Promise.reject(e);
	});
}
// node_modules/axios/lib/helpers/validator.js
var $r = {};
[
	"object",
	"boolean",
	"number",
	"function",
	"string",
	"symbol"
].forEach((e, t) => {
	$r[e] = function(n) {
		return typeof n === e || "a" + (t < 1 ? "n " : " ") + e;
	};
});
var ei = {};
$r.transitional = function(e, t, n) {
	function r(e, t) {
		return "[Axios v" + Er + "] Transitional option '" + e + "'" + t + (n ? ". " + n : "");
	}
	return (n, i, a) => {
		if (e === !1) throw new H(r(i, " has been removed" + (t ? " in " + t : "")), H.ERR_DEPRECATED);
		return t && !ei[i] && (ei[i] = !0, console.warn(r(i, " has been deprecated since v" + t + " and will be removed in the near future"))), !e || e(n, i, a);
	};
}, $r.spelling = function(e) {
	return (t, n) => (console.warn(`${n} is likely a misspelling of ${e}`), !0);
};
function ti(e, t, n) {
	if (typeof e != "object" || !e) throw new H("options must be an object", H.ERR_BAD_OPTION_VALUE);
	let r = Object.keys(e), i = r.length;
	for (; i-- > 0;) {
		let a = r[i], o = Object.prototype.hasOwnProperty.call(t, a) ? t[a] : void 0;
		if (o) {
			let t = e[a], n = t === void 0 || o(t, a, e);
			if (n !== !0) throw new H("option " + a + " must be " + n, H.ERR_BAD_OPTION_VALUE);
		} else if (n !== !0) throw new H("Unknown option " + a, H.ERR_BAD_OPTION);
	}
}
var ni = {
	assertOptions: ti,
	validators: $r
}, X = ni.validators, ri = (e) => {
	if (e == null || z.isPlainObject(e) || e instanceof B) return !0;
	try {
		return z.isObject(e) && z.getSafeProp(e, Symbol.toStringTag) === "AxiosHeaders" && [
			"toJSON",
			"set",
			"get",
			"has",
			"delete",
			"clear",
			"normalize",
			"concat",
			"toString",
			Symbol.iterator
		].every((t) => z.isFunction(z.getSafeProp(e, t)));
	} catch {
		return !1;
	}
}, Z = class {
	constructor(e) {
		this.defaults = e || {}, this.interceptors = {
			request: new Yt(),
			response: new Yt()
		};
	}
	async request(e, t) {
		try {
			return await this._request(e, t);
		} catch (e) {
			if (e instanceof Error) try {
				let t = {};
				Error.captureStackTrace ? Error.captureStackTrace(t) : t = /* @__PURE__ */ Error();
				let n = t.stack, r = "";
				if (typeof n == "string") {
					let e = n.indexOf("\n");
					r = e === -1 ? "" : n.slice(e + 1);
				}
				if (!e.stack) e.stack = r;
				else if (r) {
					let t = r.indexOf("\n"), n = t === -1 ? -1 : r.indexOf("\n", t + 1), i = n === -1 ? r : r.slice(n + 1), a = String(e.stack), o = jt(e, a), s = o === -1 ? a : a.slice(0, o), c = o === -1 ? "" : a.slice(o);
					s.endsWith(i) || (e.stack = s + "\n" + r + c);
				}
			} catch {}
			throw e;
		}
	}
	_request(e, t) {
		t = typeof e == "string" ? Xn(this.defaults, z.isObject(t) || z.isFunction(t) ? t : {}, e) : J(this.defaults, e || {});
		let { transitional: n, paramsSerializer: r, headers: i } = t;
		n !== void 0 && ni.assertOptions(n, {
			silentJSONParsing: X.transitional(X.boolean),
			forcedJSONParsing: X.transitional(X.boolean),
			clarifyTimeoutError: X.transitional(X.boolean),
			legacyInterceptorReqResOrdering: X.transitional(X.boolean),
			advertiseZstdAcceptEncoding: X.transitional(X.boolean),
			validateStatusUndefinedResolves: X.transitional(X.boolean),
			encodeBasicAuthUsername: X.transitional(X.boolean)
		}, !1), r != null && (z.isFunction(r) ? t.paramsSerializer = { serialize: r } : ni.assertOptions(r, {
			encode: X.function,
			serialize: X.function
		}, !0)), t.allowAbsoluteUrls !== void 0 || (z.hasOwnProp(this.defaults, "allowAbsoluteUrls") && this.defaults.allowAbsoluteUrls !== void 0 ? t.allowAbsoluteUrls = this.defaults.allowAbsoluteUrls : t.allowAbsoluteUrls = !0), ni.assertOptions(t, {
			baseUrl: X.spelling("baseURL"),
			withXsrfToken: X.spelling("withXSRFToken"),
			serializeErrorResponse: X.boolean
		}, !0), t.method = (z.getSafeProp(t, "method") || z.getSafeProp(this.defaults, "method") || "get").toLowerCase();
		let a = z.getSafeProp(i, "common"), o = z.getSafeProp(i, t.method), s = i && z.merge(ri(a) ? a : void 0, ri(o) ? o : void 0);
		i && z.forEach(pn.concat("common"), (e) => {
			ri(z.getSafeProp(i, e)) && delete i[e];
		}), t.headers = B.concat(s, i);
		let c = [], l = !0;
		this.interceptors.request.forEach(function(e) {
			if (typeof e.runWhen == "function" && e.runWhen(t) === !1) return;
			l &&= e.synchronous;
			let n = t.transitional || Xt;
			n && n.legacyInterceptorReqResOrdering ? c.unshift(e.fulfilled, e.rejected) : c.push(e.fulfilled, e.rejected);
		});
		let u = [];
		this.interceptors.response.forEach(function(e) {
			u.push(e.fulfilled, e.rejected);
		});
		let d, f = 0, p;
		if (!l) {
			let e = [Qr.bind(this), void 0];
			for (e.unshift(...c), e.push(...u), p = e.length, d = Promise.resolve(t); f < p;) d = d.then(e[f++], e[f++]);
			return d;
		}
		p = c.length;
		let m = t;
		for (; f < p;) {
			let e = c[f++], t = c[f++];
			try {
				m = e ? e(m) : m;
			} catch (e) {
				if (!t) {
					d = Promise.reject(e);
					break;
				}
				try {
					let n = t.call(this, e);
					z.isThenable(n) && (d = Promise.resolve(n).then(() => Qr.call(this, m)));
				} catch (e) {
					d = Promise.reject(e);
				}
				break;
			}
		}
		if (!d) try {
			d = Qr.call(this, m);
		} catch (e) {
			d = Promise.reject(e);
		}
		for (f = 0, p = u.length; f < p;) d = d.then(u[f++], u[f++]);
		return d;
	}
	getUri(e) {
		return e = J(this.defaults, e), Jr(e, () => qr.getAdapter(e.adapter || G.adapter, e)), Ut(In(e.baseURL, e.url, e.allowAbsoluteUrls, e), e.params, e.paramsSerializer);
	}
};
z.forEach([
	"delete",
	"get",
	"head",
	"options"
], function(e) {
	Z.prototype[e] = async function(t, n) {
		return this.request(J(n || {}, {
			method: e,
			url: t,
			data: n && z.hasOwnProp(n, "data") ? n.data : void 0
		}));
	};
}), z.forEach([
	"post",
	"put",
	"patch",
	"query"
], function(e) {
	function t(t) {
		return async function(n, r, i) {
			return this.request(J(i || {}, {
				method: e,
				headers: t ? { "Content-Type": "multipart/form-data" } : {},
				url: n,
				data: r
			}));
		};
	}
	Z.prototype[e] = t(), e !== "query" && (Z.prototype[e + "Form"] = t(!0));
});
// node_modules/axios/lib/cancel/CancelToken.js
var ii = class e {
	constructor(e) {
		if (typeof e != "function") throw TypeError("executor must be a function.");
		let t;
		this.promise = new Promise(function(e) {
			t = e;
		});
		let n = this;
		this.promise.then((e) => {
			if (!n._listeners) return;
			let t = n._listeners.length;
			for (; t-- > 0;) n._listeners[t](e);
			n._listeners = null;
		}), this.promise.then = (e) => {
			let t, r = new Promise((e) => {
				n.subscribe(e), t = e;
			}).then(e);
			return r.cancel = function() {
				n.unsubscribe(t);
			}, r;
		}, e(function(e, r, i) {
			n.reason || (n.reason = new _n(e, r, i), t(n.reason));
		});
	}
	throwIfRequested() {
		if (this.reason) throw this.reason;
	}
	subscribe(e) {
		this.reason ? e(this.reason) : this._listeners ? this._listeners.push(e) : this._listeners = [e];
	}
	unsubscribe(e) {
		if (!this._listeners) return;
		let t = this._listeners.indexOf(e);
		t !== -1 && this._listeners.splice(t, 1);
	}
	toAbortSignal() {
		let e = new AbortController(), t = (t) => {
			e.abort(t);
		};
		return this.subscribe(t), e.signal.unsubscribe = () => this.unsubscribe(t), e.signal;
	}
	static source() {
		let t;
		return {
			token: new e(function(e) {
				t = e;
			}),
			cancel: t
		};
	}
};
// node_modules/axios/lib/helpers/spread.js
function ai(e) {
	return function(t) {
		return e.apply(null, t);
	};
}
// node_modules/axios/lib/helpers/isAxiosError.js
function oi(e) {
	return z.isObject(e) && e.isAxiosError === !0;
}
// node_modules/axios/lib/helpers/HttpStatusCode.js
var si = {
	Continue: 100,
	SwitchingProtocols: 101,
	Processing: 102,
	EarlyHints: 103,
	Ok: 200,
	Created: 201,
	Accepted: 202,
	NonAuthoritativeInformation: 203,
	NoContent: 204,
	ResetContent: 205,
	PartialContent: 206,
	MultiStatus: 207,
	AlreadyReported: 208,
	ImUsed: 226,
	MultipleChoices: 300,
	MovedPermanently: 301,
	Found: 302,
	SeeOther: 303,
	NotModified: 304,
	UseProxy: 305,
	Unused: 306,
	TemporaryRedirect: 307,
	PermanentRedirect: 308,
	BadRequest: 400,
	Unauthorized: 401,
	PaymentRequired: 402,
	Forbidden: 403,
	NotFound: 404,
	MethodNotAllowed: 405,
	NotAcceptable: 406,
	ProxyAuthenticationRequired: 407,
	RequestTimeout: 408,
	Conflict: 409,
	Gone: 410,
	LengthRequired: 411,
	PreconditionFailed: 412,
	PayloadTooLarge: 413,
	ContentTooLarge: 413,
	UriTooLong: 414,
	UnsupportedMediaType: 415,
	RangeNotSatisfiable: 416,
	ExpectationFailed: 417,
	ImATeapot: 418,
	MisdirectedRequest: 421,
	UnprocessableEntity: 422,
	UnprocessableContent: 422,
	Locked: 423,
	FailedDependency: 424,
	TooEarly: 425,
	UpgradeRequired: 426,
	PreconditionRequired: 428,
	TooManyRequests: 429,
	RequestHeaderFieldsTooLarge: 431,
	UnavailableForLegalReasons: 451,
	InternalServerError: 500,
	NotImplemented: 501,
	BadGateway: 502,
	ServiceUnavailable: 503,
	GatewayTimeout: 504,
	HttpVersionNotSupported: 505,
	VariantAlsoNegotiates: 506,
	InsufficientStorage: 507,
	LoopDetected: 508,
	NotExtended: 510,
	NetworkAuthenticationRequired: 511,
	WebServerReturnsAnUnknownError: 520,
	WebServerIsDown: 521,
	ConnectionTimedOut: 522,
	OriginIsUnreachable: 523,
	TimeoutOccurred: 524,
	SslHandshakeFailed: 525,
	InvalidSslCertificate: 526
};
Object.entries(si).forEach(([e, t]) => {
	si[t] === void 0 && (si[t] = e);
});
// node_modules/axios/lib/axios.js
function ci(e) {
	let t = new Z(e), r = n(Z.prototype.request, t);
	return z.extend(r, Z.prototype, t, { allOwnKeys: !0 }), z.extend(r, t, null, { allOwnKeys: !0 }), r.create = function(t) {
		return ci(J(e, t));
	}, r;
}
var Q = ci(G);
Q.Axios = Z, Q.CanceledError = _n, Q.CancelToken = ii, Q.isCancel = gn, Q.VERSION = Er, Q.toFormData = Rt, Q.AxiosError = H, Q.Cancel = Q.CanceledError, Q.all = function(e) {
	return Promise.all(e);
}, Q.spread = ai, Q.isAxiosError = oi, Q.mergeConfig = J, Q.AxiosHeaders = B, Q.formToJSON = (e) => fn(z.isHTMLForm(e) ? new FormData(e) : e), Q.getAdapter = qr.getAdapter, Q.HttpStatusCode = si, Q.default = Q;
// src/services/api.ts
var $ = Q.create({
	baseURL: "https://tone-nueron.onrender.com",
	headers: { "Content-Type": "application/json" },
	timeout: 2e4
});
$.interceptors.request.use((e) => {
	let t = sessionStorage.getItem("access_token");
	return t && (e.headers.Authorization = `Bearer ${t}`), e;
});
// src/services/nemuAuth.ts
function li(e) {
	if (typeof e.access_token != "string" || typeof e.refresh_token != "string" || !e.access_token || !e.refresh_token) throw Error("Invalid authentication response.");
	sessionStorage.setItem("access_token", e.access_token), sessionStorage.setItem("refresh_token", e.refresh_token);
}
async function ui(e, t) {
	let { data: n } = await $.post("/api/v1/auth/login", {
		email: e,
		password: t
	});
	li(n);
}
async function di(e) {
	await $.post("/api/v1/auth/signup/start", { email: e });
}
async function fi(e) {
	await $.post("/api/v1/auth/signup/resend", { email: e });
}
async function pi(e, t) {
	let { data: n } = await $.post("/api/v1/auth/signup/verify", {
		email: e,
		otp: t
	});
	if (typeof n.registration_token != "string" || !n.registration_token || !Number.isFinite(n.expires_in) || n.expires_in <= 0) throw Error("Invalid verification response.");
	return n;
}
async function mi(e) {
	let { data: t } = await $.post("/api/v1/auth/signup/complete", e);
	li(t);
}
function hi(e) {
	let t = e, n = t?.response?.status, r = t?.response?.data?.detail;
	switch (n) {
		case 400: return typeof r == "string" ? r : "Invalid or expired verification.";
		case 401: return "Incorrect email or password.";
		case 403: return typeof r == "string" ? r : "Account verification is required.";
		case 409: return "Account already exists. Please sign in.";
		case 422: return "Please check your entered details.";
		case 429: return "Too many attempts. Please wait before trying again.";
		case 500:
		case 502:
		case 503:
		case 504: return "Service temporarily unavailable. Please try again later.";
		default: return t?.response ? "Authentication failed. Please try again." : "Unable to complete the request. Please try again.";
	}
}
export { hi as authError, mi as completeSignup, ui as login, fi as resendSignup, di as startSignup, pi as verifySignup };
