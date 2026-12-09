class ResearchProviderError(RuntimeError):
    """Raised when an external research provider fails."""

    def __init__(
        self,
        provider: str,
        message: str,
    ):
        self.provider = provider
        self.message = message

        super().__init__(
            f"{provider}: {message}"
        )