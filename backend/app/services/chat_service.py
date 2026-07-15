import sqlite3

from fastapi import HTTPException

from app.services.openai_service import OpenAIService

from app.repository.place_repository import PlaceRepository

from app.services.place_service import row_to_place_summary

from app.schemas.chat import (
    ChatRequestType,
    ChatRequest,
)

class ChatService:

    def __init__(
        self,
        db: sqlite3.Connection,
    ):

        self.repository = PlaceRepository(db)

        self.openai = OpenAIService()
    
    def chat(
        self,
        request: ChatRequest,
    ):

        ai_result = self.openai.chat(
            request.type,
            request.message,
        )

        if request.type == ChatRequestType.TRAVEL_PLAN:

            return self._travel_plan(ai_result)

        return self._place_list(
            request.type,
            ai_result,
        )
    
    def _travel_plan(
        self,
        ai_result: dict,
    ):

        result = []

        for day in ai_result["days"]:

            rows = self.repository.find_places_by_titles(
                day["places"]
            )

            result.append(

                {

                    "day": day["day"],

                    "places": [

                        row_to_place_summary(row)

                        for row in rows

                    ]

                }

            )

        return {

            "type": "travel_plan",

            "answer": ai_result["answer"],

            "days": result

        }
    
    def _place_list(

        self,

        request_type,

        ai_result,

    ):

        rows = self.repository.find_places_by_titles(

            ai_result["places"]

        )

        return {

            "type": request_type,

            "answer": ai_result["answer"],

            "places":[

                row_to_place_summary(row)

                for row in rows

            ]

        }