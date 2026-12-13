class CampusPayError(Exception):
    pass


class NegativeBalanceError(CampusPayError):
    pass


class InvalidProfileError(CampusPayError):
    pass


class InsufficientFundsError(CampusPayError):
    pass


class DuplicateAccountError(CampusPayError):
    pass


class AccountNotFoundError(CampusPayError):
    pass


class MissingApiKeyError(CampusPayError):
    pass


class NotificationFailedError(CampusPayError):
    pass
