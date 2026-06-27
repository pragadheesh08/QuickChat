import { useEffect, useState } from "react";
import { getChatMessages, sendMessage } from "../services/chat";
import { useChatInfo, useUserInfo } from "./ServerState";

export default function ChatWindow({
  selectedChat, setSelectedChat
}) {
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const { chat_title, chat_recipient, chat_last_time } = useChatInfo(selectedChat);
  const { user_id } = useUserInfo()

  useEffect(() => {
    async function getMessages() {
      if (!selectedChat) {
        return
      }
      let msgList = await getChatMessages(selectedChat)
      console.log(msgList);
      setMsgs(msgList);
    }
    getMessages()
  }, [selectedChat])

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

      </div>

      {/* Input */}
      <div className="border-t bg-white p-4 justify-bottom">

        <div className="flex items-center gap-3 rounded-full border px-4 py-2">

          <input
            className="flex-1 outline-none"
            placeholder="Type a message..."
            value={text}
            onChange={(e) => setText(e.target.value)}
          />

          <button className={`rounded-full bg-gray-100 px-5 py-2 text-gray-900 border border-gray-900 hover:bg-gray-200`} onClick={() => { sendMessage(selectedChat, text); setText(""); setSelectedChat(selectedChat) }}>
            Send
          </button>

        </div>

      </div>

    </div>
  );
}