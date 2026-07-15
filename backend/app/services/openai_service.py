import json

from app.chat.openai_client import client
from app.settings import settings
from app.chat.prompt_factory import PromptFactory
from app.schemas.chat import ChatRequestType


class OpenAIService:


    def chat(
        self,
        request_type: ChatRequestType,
        message: str,
    ):

        prompt = PromptFactory.get_prompt(
            request_type
        )


        response = client.chat.completions.create(

            model=settings.OPENAI_MODEL,

            response_format={
                "type": "json_object"
            },

            messages=[

                {
                    "role": "system",
                    "content": prompt,
                },

                {
                    "role": "user",
                    "content": message,
                }

            ],
        )


        content = response.choices[0].message.content


        return json.loads(content)