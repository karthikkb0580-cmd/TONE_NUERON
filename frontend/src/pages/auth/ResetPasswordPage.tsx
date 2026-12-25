import { useEffect } from "react";

export default function ResetPasswordPage() {
    useEffect(() => {
        window.location.replace(
            "/nemu-original/index.html?auth=forgot"
        );
    }, []);

    return null;
}
