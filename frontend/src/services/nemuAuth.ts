import api from "./api";

interface TokenPair {
  access_token: string;
  refresh_token: string;
}

interface RegistrationGrant {
  registration_token: string;
  expires_in: number;
}

interface ProfileDetails {
  email: string;
  registration_token: string;
  full_name: string;
  phone_number: string;
  password: string;
}

function saveSession(data: TokenPair) {
  if (
    typeof data.access_token !== "string" ||
    typeof data.refresh_token !== "string" ||
    !data.access_token ||
    !data.refresh_token
  ) {
    throw new Error("Invalid authentication response.");
  }

  sessionStorage.setItem("access_token", data.access_token);
  sessionStorage.setItem("refresh_token", data.refresh_token);
}

export async function login(email: string, password: string) {
  const { data } = await api.post<TokenPair>(
    "/api/v1/auth/login",
    { email, password }
  );

  saveSession(data);
}

export async function startSignup(email: string) {
  await api.post(
    "/api/v1/auth/signup/start",
    { email }
  );
}

export async function resendSignup(email: string) {
  await api.post(
    "/api/v1/auth/signup/resend",
    { email }
  );
}

export async function verifySignup(
  email: string,
  otp: string
): Promise<RegistrationGrant> {
  const { data } = await api.post<RegistrationGrant>(
    "/api/v1/auth/signup/verify",
    { email, otp }
  );

  if (
    typeof data.registration_token !== "string" ||
    !data.registration_token ||
    !Number.isFinite(data.expires_in) ||
    data.expires_in <= 0
  ) {
    throw new Error("Invalid verification response.");
  }

  return data;
}

export async function completeSignup(profile: ProfileDetails) {
  const { data } = await api.post<TokenPair>(
    "/api/v1/auth/signup/complete",
    profile
  );

  saveSession(data);
}

export function authError(error: unknown): string {
  const failure = error as {
    response?: {
      status?: number;
      data?: {
        detail?: unknown;
      };
    };
  };

  const status = failure?.response?.status;
  const detail = failure?.response?.data?.detail;

  switch (status) {
    case 400:
      return typeof detail === "string"
        ? detail
        : "Invalid or expired verification.";

    case 401:
      return "Incorrect email or password.";

    case 403:
      return typeof detail === "string"
        ? detail
        : "Account verification is required.";

    case 409:
      return "Account already exists. Please sign in.";

    case 422:
      return "Please check your entered details.";

    case 429:
      return "Too many attempts. Please wait before trying again.";

    case 500:
    case 502:
    case 503:
    case 504:
      return "Service temporarily unavailable. Please try again later.";

    default:
      return failure?.response
        ? "Authentication failed. Please try again."
        : "Unable to complete the request. Please try again.";
  }
}
