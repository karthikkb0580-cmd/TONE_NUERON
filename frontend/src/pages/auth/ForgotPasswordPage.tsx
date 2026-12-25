import { useEffect } from "react";

export default function ForgotPasswordPage() {
    useEffect(() => {
        window.location.replace(
            "/nemu-original/index.html?auth=forgot"
        );
    }, []);

    return null;
}
