import { useState } from "react";
import ChatBar from "../components/ChatBar";
import ChatWindow from "../components/ChatWindow";


function Dashboard() {
  const [selectedChat, setSelectedChat] = useState("");

  return (
    <>
      <div className="grid h-screen grid-cols-1 md:grid-cols-[3fr_9fr] bg-background">

        <div className={`col-1 md:col-1" ${selectedChat != "" ? "hidden md:block" : ""}`}>
          <ChatBar
            selectedChat={selectedChat}
            setSelectedChat={setSelectedChat} />
        </div>

        <div className={`col-2 md:flex-col ${selectedChat == "" ? "hidden md:block" : ""}`}>
          <ChatWindow
            selectedChat={selectedChat}
            setSelectedChat={setSelectedChat}
          />
        </div>

      </div>

    </>
  )
}

export default Dashboard;