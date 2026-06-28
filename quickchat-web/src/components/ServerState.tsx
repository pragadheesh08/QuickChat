import { useEffect, useRef, useState } from "react";
import { authGetMyInfo, authGetUserInfo } from "../services/auth";
import { useNavigate } from "react-router-dom";
import { getAllChats as getChats, getChatInfo, getChatMessages } from "../services/chat";


export function useUserInfo(user_id = null) {
  let navigate = useNavigate();

  const [userInfo, setUserinfo] = useState<{ user_id: string; user_name: string; user_email: string, last_seen: string }>(
    {
      "user_id": "",
      "user_name": "",
      "user_email": "",
      "last_seen": "",
    }
  );

  useEffect(() => {
    async function getInfo() {
      let user: any;
      if (user_id) {
        user = await authGetUserInfo(user_id);
      } else {
        user = await authGetMyInfo();
      }
      if (user.user_id == "") {
        await navigate("/")
      }
      setUserinfo(user);
    }
    getInfo()
  }, [])
  return userInfo;
}

async function getChatInfoFromId(chat_id: string) {
  if (!chat_id) {
    return;
  }
  const chat = await getChatInfo(chat_id);

  const toUser = await authGetUserInfo(chat.chat_to);

  const lastMsg = await getChatMessages(chat_id, 0, 1)

  let lastContent = ""
  let lastTime = ""
  if (lastMsg) {
    lastContent = lastMsg[0].msg_content;
    lastTime = lastMsg[0].msg_created_at
  }
  return {
    "chat_id": chat.chat_id,
    "chat_title": chat.chat_title,
    "chat_recipient": toUser.user_name,
    "chat_last_msg": lastContent,
    "chat_last_time": lastTime,
  };
}

export function useChatInfo(chat_id: string) {

  const [chatInfo, setChatInfo] = useState<
    {
      chat_id: string;
      chat_title: string;
      chat_recipient: string;
      chat_last_msg: string;
      chat_last_time: string;
    }>(
      {
        "chat_id": "",
        "chat_title": "",
        "chat_recipient": "",
        "chat_last_msg": "",
        "chat_last_time": "",
      }
    );

  useEffect(() => {
    async function getInfo() {
      const chat = await getChatInfoFromId(chat_id)
      if (chat) {
        setChatInfo(chat);
      }

    }
    getInfo()
  }, [chat_id]);

  return chatInfo;
}

export function useChats() {
  let [chats, setChats] = useState([]);

  useEffect(() => {
    async function loadData() {
      const out = await getChats(0, 100);

      const ChatsArray = await Promise.all(out.map(async (chat: { id: string; }) => {
        const info = await getChatInfoFromId(chat.id)
        return info;
      }))
      setChats(ChatsArray);
    }
    loadData();
  }, [])

  return chats;
}


export function useWebSocket(events: Record<string, (model: any) => void>) {
  const URL = import.meta.env.VITE_API_URL + "/v1/notify/events";
  const socketRef = useRef(null);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const socket = new WebSocket(URL);
    socketRef.current = socket;

    socket.onopen = () => {
      const req = JSON.stringify(
        {
          subscriptions: Object.keys(events)
        }
      )
      socket.send(req);
      setConnected(true);
    };

    socket.onmessage = (event) => {

      // If your server sends JSON:
      const data = JSON.parse(event.data);

      events[data.type](JSON.parse(data.content));

      socket.send(JSON.stringify(
        {
          ack: true
        }
      ));

    };

    socket.onerror = (error) => {
      console.error("WebSocket error:", error);
    };

    socket.onclose = () => {
      console.log("Disconnected from socket");
      setConnected(false);
    };

    return () => {
      socket.close();
    };
  }, [events]);

  return {
    connected,
  };
}