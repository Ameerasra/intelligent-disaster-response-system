
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List


class Performative(Enum):
    """
    Defines the types of messages agents can exchange.
    """

    INFORM = "INFORM"
    PROPOSE = "PROPOSE"
    ACCEPT = "ACCEPT"
    REJECT = "REJECT"


@dataclass
class Message:
    """
    Represents a message exchanged between two agents.
    """

    sender: str
    receiver: str
    performative: Performative
    content: str
    timestamp: str = field(
        default_factory=lambda: datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )


class MessageLog:
    """
    Stores and manages communication between agents.
    """

    def __init__(self):
        self.messages: List[Message] = []

    def send_message(
        self,
        sender: str,
        receiver: str,
        performative: Performative,
        content: str
    ):
        """
        Creates a message and adds it to the communication log.
        """

        message = Message(
            sender=sender,
            receiver=receiver,
            performative=performative,
            content=content
        )

        self.messages.append(message)

        return message

    def get_messages(self):
        """
        Returns all exchanged messages.
        """

        return self.messages

    def clear(self):
        """
        Clears the communication history.
        """

        self.messages.clear()

    def display_messages(self):
        """
        Displays the communication history.
        """

        for message in self.messages:
            print(
                f"[{message.performative.value}] "
                f"{message.sender} -> {message.receiver}: "
                f"{message.content}"
            )
