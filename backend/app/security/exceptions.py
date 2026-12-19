class SecurityError(Exception):
    pass


class SecurityUnavailableError(SecurityError):
    pass


class SecurityPolicyError(SecurityError):
    pass


class SecurityValidationError(SecurityError):
    pass
