from app.schemas.chat import ChatRequestType

from app.chat.prompts import PROMPTS


class PromptFactory:

    @staticmethod
    def get_prompt(
        request_type: ChatRequestType,
    ) -> str:

        return PROMPTS.get(
            request_type,
            PROMPTS[ChatRequestType.TRAVEL_PLAN],
        )