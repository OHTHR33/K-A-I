
class UsageTracker:
    def __init__(self, max_requests=20):
        self.max_requests = max_requests
        self.requests = 0
        self.input_tokens = 0
        self.output_tokens = 0

    def can_request(self):
        # check request limit
        return self.requests < self.max_requests

    def record_request(self, response):
        # count api responses
        self.requests += 1

        usage = getattr(response, "usage", None)

        if usage is not None:
            self.input_tokens += usage.input_tokens
            self.output_tokens += usage.output_tokens

    def get_summary(self):
        return {
            "requests": self.requests,
            "max_requests": self.max_requests,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens
        }
