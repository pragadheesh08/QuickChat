import { useEffect, useState } from "react";
import { useAuth } from "./AuthContext";
import { getChatMessages, sendMessage } from "../services/chat";

export default function ChatWindow({
  selectedChat,
}) {
  const { authManager, user_id } = useAuth();
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");

  useEffect(() => {
    async function getMessages() {
      setMsgs(await getChatMessages(authManager, selectedChat));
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

          <button className="md:hidden">
            ←
          </button>


          <div>

            <h2 className="font-semibold">
              John Doe
            </h2>

            <p className="text-sm text-surface">
              Online
            </p>

          </div>

        </div>

      </div>

      {/* Messages */}
      <div className="flex-1 flex-col-rev overflow-y-auto p-6 space-y-5">

        {
          msgs.reverse().map(
            (msg) => (
              <div className={(msg.from_uid == user_id) ? "flex justify-end" : "flex"}>
                <div className={(msg.from_uid == user_id) ? "rounded-2xl rounded-br-sm bg-white px-4 py-3 shadow" : "rounded-2xl rounded-bl-sm bg-white px-4 py-3 shadow"}>
                  {msg.content}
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

          <button className={`rounded-full bg-grey-150 px-5 py-2 text-grey-30 hover:bg-grey-100 border-black`} onClick={() => { sendMessage(authManager, selectedChat, text); }}>
            Send
          </button>

        </div>

      </div>

    </div>
  );
}