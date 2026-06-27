import { useEffect, useState } from "react";
import ChatBar from "../components/ChatBar";
import ChatWindow from "../components/ChatWindow";


function Dashboard() {
  const [selectedChat, setSelectedChat] = useState("");
  return (
    <>

      <div className="grid h-screen grid-cols-1 md:grid-cols-[3fr_9fr] bg-background">
        <div className="col-2 bg-blue">

        </div>
        <div className="flex-1 md:col-1">
          <ChatBar
            selectedChat={selectedChat}
            setSelectedChat={setSelectedChat} />
        </div>

        <div className="flex-1 md:flex-col">
          <ChatWindow
            selectedChat={selectedChat}
          />
        </div>

      </div>

    </>
  )
}

export default Dashboard;