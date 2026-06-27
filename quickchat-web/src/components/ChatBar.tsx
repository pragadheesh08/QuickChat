import { useChats, useUserInfo } from "./ServerState";


export default function ChatBar({ selectedChat, setSelectedChat }) {
  const { user_name } = useUserInfo();

  const chats = useChats()



  return (
    <div className="sm:flex-1 md:flex-col h-screen border-r bg-white flex flex-col">

      {/* Header */}
      <div className="p-4 border-b">
        <h1 className="text-2xl font-bold">Welcome {user_name}</h1>

        {/* <input
          type="text"
          placeholder="Search..."
          className="mt-3 w-full rounded-lg border px-4 py-2 outline-none focus:ring-2 focus:ring-primary"
        /> */}
      </div>

      {/* Chat List */}
      <div className="flex-1 overflow-y-auto">
        {
          chats.map(chat =>
          (
            <div key={chat.chat_id} className={`flex items-center gap-3 p-4 cursor-pointer hover:bg-gray-100 bg-surface ${(chat.chat_id == selectedChat) ? "border-r-4 border-primary" : ""}`}>
              <div className="flex-1" onClick={() => { setSelectedChat(chat.chat_id) }}>
                <div className="flex justify-between">
                  <h3 className="font-semibold">{chat.chat_title}</h3>
                  <span className="text-xs text-gray-500">{chat.chat_last_time}</span>
                </div>
                <p className="text-sm text-gray-500 truncate">
                  {chat.chat_last_msg}
                </p>
              </div>
            </div>)
          )
        }
      </div>
      <button className="fixed bottom-6 left-6 h-14 w-14 rounded-full bg-primary text-white shadow-lg hover:bg-primary transition">
        <i className="bi bi-plus-square-fill"></i>
      </button>
    </div >

  );
}