
class MockFinancialModel:
    """
    Simulates an AI model response without requiring API credits.
    """

    def invoke(self, message):
        question = (
            message.content
            if hasattr(message, "content")
            else str(message)
        )

        return type(
            "MockResponse",
            (),
            {
                "content": (
                    "FinSight AI Development Mode\n\n"
                    f"You asked: {question}\n\n"
                    "This is a simulated AI response. "
                    "Live OpenAI reasoning is not enabled yet. "
                    "Financial analytics will be supplied by "
                    "FinSight AI's verified financial tools."
                )
            }
        )()


def get_mock_model():
    return MockFinancialModel()
