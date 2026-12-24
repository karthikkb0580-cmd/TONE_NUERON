import { Link } from "react-router-dom"

export default function AuthActions() {
    return (
        <div className="tn-auth-actions">
            <Link to="/login" className="tn-button tn-button-secondary">
                Sign in
            </Link>

            <Link to="/register" className="tn-button tn-button-primary">
                Sign up
                <span aria-hidden="true">↗</span>
            </Link>
        </div>
    )
}
