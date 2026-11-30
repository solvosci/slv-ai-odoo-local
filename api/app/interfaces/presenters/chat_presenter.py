from ...domain.entities.reply import Reply


class ChatPresenter:
    def present(self, reply: Reply) -> dict:
        confirmation = None
        if reply.confirmation:
            confirmation = vars(reply.confirmation)
        return {
            "type": reply.type,
            "reply": reply.text,
            "confirmation": confirmation,
        }
