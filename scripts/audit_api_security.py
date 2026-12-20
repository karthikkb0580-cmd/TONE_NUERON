from backend.app.main import app
from backend.app.security.api_config import get_api_security_policies
from backend.app.security.account_config import get_account_security_settings
from backend.app.security.api_guard import APISecurityGuard
from backend.app.security.account_guard import AccountSecurityGuard

schema = app.openapi()

api_guard = APISecurityGuard(
    None,
    get_api_security_policies(),
)

account_guard = AccountSecurityGuard(
    None,
    get_account_security_settings(),
)

methods = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
    "head",
    "options",
}

total = 0
authenticated = 0
protected = 0
review = 0

for path, operations in sorted(schema.get("paths", {}).items()):
    for method, operation in operations.items():
        if method not in methods:
            continue

        total += 1

        security = operation.get(
            "security",
            schema.get("security", []),
        )

        requires_auth = bool(security) and all(
            bool(item) for item in security
        )

        api_protected = api_guard.is_protected(path)

        if requires_auth:
            authenticated += 1

        if api_protected:
            protected += 1

        api_policies = (
            api_guard.resolve_policies(path, method.upper())
            if api_protected
            else []
        )

        account_policies = (
            account_guard.resolve_policies(path, method.upper())
            if requires_auth
            else []
        )

        status = "CONFIGURED"

        if requires_auth and not api_protected:
            status = "REVIEW"
            review += 1

        print("=" * 75)
        print(f"Endpoint: {method.upper()} {path}")
        print(f"Authentication declared: {requires_auth}")
        print(f"API protected: {api_protected}")
        print(f"API policies: {api_policies}")
        print(f"Candidate account policies: {account_policies}")
        print(f"Status: {status}")

print("=" * 75)
print(f"Total endpoints: {total}")
print(f"Authentication declared: {authenticated}")
print(f"API protected endpoints: {protected}")
print(f"Endpoints requiring review: {review}")