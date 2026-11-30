from dataclasses import dataclass

from ...application.use_cases.send_decision import SendDecisionUseCase
from ...application.use_cases.send_message import SendMessageUseCase
from ...domain.entities.decision import Decision
from ...domain.entities.image import Image
from ..presenters.chat_presenter import ChatPresenter


@dataclass
class ChatController:
    send_message_use_case: SendMessageUseCase
    send_decision_use_case: SendDecisionUseCase
    presenter: ChatPresenter

    def handle_chat(self, request_data: dict) -> dict:
        if request_data.get("decision"):
            reply = self._decide(request_data)
        else:
            reply = self._message(request_data)
        return self.presenter.present(reply)

    def _message(self, data):
        received = data.get("images")
        if not received:
            received = []

        images = []
        for item in received:
            images.append(Image(mime_type=item["type"], data=item["data"], name=item.get("name")))

        message = data.get("message")
        if not message:
            message = ""
        return self.send_message_use_case.execute(
            data["thread_id"], data["token"], message, images)

    def _decide(self, data):
        decision_data = data["decision"]
        decision = Decision(
            interrupt_id=decision_data["interrupt_id"],
            approved=decision_data["approved"],
        )
        return self.send_decision_use_case.execute(
            data["thread_id"], data["token"], decision)
