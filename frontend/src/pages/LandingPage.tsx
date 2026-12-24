import { useEffect } from "react";

export default function LandingPage() {
  useEffect(() => {
    window.location.replace("/nemu-original/index.html");
  }, []);

  return null;
}
