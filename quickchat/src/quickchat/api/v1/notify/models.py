from pydantic import BaseModel


class NotificationPayload(BaseModel):
    type: str
    content: str


class NotificationEvent(BaseModel):
    to_users: set[str]
    payload: NotificationPayload


class SubscriptionRequest(BaseModel):
    subscriptions: set[str]


class NotificationAck(BaseModel):
    ack: bool
