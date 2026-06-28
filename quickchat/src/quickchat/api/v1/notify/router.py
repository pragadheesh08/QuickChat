import asyncio
from asyncio import Queue, wait
from uuid import uuid4

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from quickchat.api.v1.auth.router import get_current_user_for_ws
from quickchat.api.v1.notify import notificationManager
from quickchat.api.v1.notify.models import NotificationAck, NotificationEvent, SubscriptionRequest

router = APIRouter(prefix="/v1/notify")


async def authenticateTokens(tokens):
    if not tokens:
        return

    try:
        return await get_current_user_for_ws(tokens)

    except HTTPException:
        return
    except ValueError:
        return


@router.websocket("/events")
async def websocket_endpoint(websocket: WebSocket):
    tokens = websocket.cookies.get("tokens")
    user = await authenticateTokens(tokens)

    if not user:
        await websocket.close(401, "Not logged in")
        return

    await websocket.accept()

    mailbox: Queue[NotificationEvent] = Queue()
    con_id = str(uuid4())
    user_id = user.id
    req = SubscriptionRequest.model_validate_json(await websocket.receive_text())

    notificationManager.connect(mailbox, con_id, user_id, req.subscriptions)
    print("Connected", con_id, user_id, req.subscriptions)

    try:
        while True:
            done, pending = await wait(
                [asyncio.create_task(mailbox.get()), asyncio.create_task(websocket.receive())],
                return_when=asyncio.FIRST_COMPLETED,
            )

            for task in pending:
                task.cancel()

                try:
                    await task
                except asyncio.CancelledError:
                    pass

            result = done.pop()

            event = result.result()
            print("sending", con_id, user_id, event)

            if type(event) is not NotificationEvent:
                raise WebSocketDisconnect()

            await websocket.send_text(event.payload.model_dump_json())
            response = await websocket.receive_text()
            NotificationAck.model_validate_json(response)

    except WebSocketDisconnect:
        notificationManager.disconnect(user_id, con_id)
        print("disconnected", con_id, user_id, req.subscriptions)
