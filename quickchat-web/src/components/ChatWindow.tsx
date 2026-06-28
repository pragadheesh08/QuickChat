import { useEffect, useMemo, useRef, useState } from "react";
import { getChatMessages, sendMessage } from "../services/chat";
import { useChatInfo, useUserInfo, useWebSocket as useNotify } from "./ServerState";

export default function ChatWindow({
  selectedChat, setSelectedChat
}) {
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const { chat_title, chat_recipient, chat_last_time } = useChatInfo(selectedChat);
  const { user_id } = useUserInfo()

  const callbacks = useMemo(() => ({
    CHAT_MESSAGE_IN: (msg) => {

      const new_msg = {
        msg_id: msg.id,
        msg_content: msg.content,
        msg_created_at: msg.created_at,
        msg_from_uid: msg.from_uid,
      }
      setMsgs([new_msg, ...msgs]);
    }
  }), [msgs]);

  const { } = useNotify(callbacks);

  useEffect(() => {
    async function getMessages() {
      if (!selectedChat) {
        return
      }
      let msgList = await getChatMessages(selectedChat)
      setMsgs(msgList);
    }
    getMessages()
  }, [selectedChat])

  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [msgs]);


  async function onSend(e) {
    e.preventDefault();
    if (text == "") {
      return
    }

    const message = await sendMessage(selectedChat, text);
    setText("");
    if (!message) {
      alert("failed to send!")
    }

    const new_msg = {
      msg_id: message['id'],
      msg_content: message['content'],
      msg_created_at: message['created_at'],
      msg_from_uid: message['from_uid'],
    }
    setMsgs([new_msg, ...msgs]);
  }

  if (!selectedChat) {
    return <h1>
      Select a chat
    </h1>
  }

  return (

    <div className="flex flex-col h-screen bg-gray-50 justify-end">

      {/* Header */}
      <div className="flex items-center justify-between border-b bg-white px-6 py-4 shadow-sm">

        <div className="flex items-center gap-3">

          <button className="md:hidden" onClick={() => setSelectedChat("")}>
            ←
          </button>


          <div>

            <h2 className="font-semibold">
              {chat_title}
            </h2>
            <p>
              to {chat_recipient} <br />last seen {chat_last_time}
            </p>

          </div>

        </div>

      </div>

      {/* Messages */}
      <div className="flex-1 flex-col-rev overflow-y-auto p-6 space-y-5">

        {
          msgs.toReversed().map(
            (msg) => (
              <div key={msg.msg_id} className={(msg.msg_from_uid == user_id) ? "flex justify-end" : "flex"}>
                <div className={(msg.msg_from_uid == user_id) ? "rounded-2xl rounded-br-sm bg-white px-4 py-3 shadow" : "rounded-2xl rounded-bl-sm bg-white px-4 py-3 shadow"}>
                  {msg.msg_content}
                </div>
              </div>
            )
          )
        }

        <div ref={bottomRef} />

      </div>

      {/* Input */}

      <form className="border-t bg-white p-4 justify-bottom" onSubmit={onSend}>
        <div className="flex items-center gap-3 rounded-full border px-4 py-2">
          <input
            className="flex-1 outline-none"
            placeholder="Type a message..."
            value={text}
            onChange={(e) => setText(e.target.value)}
          />

          <button className="rounded-full bg-gray-100 px-5 py-2 text-gray-900 border border-gray-900 hover:bg-gray-200">
            Send
          </button>

        </div>
      </form>

    </div>
  );
}