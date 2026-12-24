import { useEffect } from "react";

export default function AuthRedirect({
  mode,
}: {
  mode: "signin" | "signup";
}) {
  useEffect(() => {
    window.location.replace(
      `/nemu-original/index.html?auth=${mode}`
    );
  }, [mode]);

  return null;
}
