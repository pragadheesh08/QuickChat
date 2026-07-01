import { api } from "./api";

const URL_PREFIX_CHAT = "/v1/chat"

export async function getAllChats(skip = 0, limit = 0) {
    const response = await api.get(`${URL_PREFIX_CHAT}/?skip=${skip}&limit=${limit}`);

    if (response.status != 200) {
        console.log("Cannot get Chats");
        return;
    }

    return response.data.map((chat) => (
        { id: chat['id'], title: chat['title'], to_uid: chat['to_uid'] }
    ));
}

export async function getChatInfo(chatID: string) {
    if (chatID == '') {
        return
    }
    const response = await api.get(`${URL_PREFIX_CHAT}/${chatID}`);

    if (response.status != 200) {
        console.log("Cannot get chat info");
        return;
    }

    let chat_id = response.data['id'];
    let chat_title = response.data['title'];
    let chat_to = response.data['to_uid'];

    return { chat_id: chat_id, chat_title: chat_title, chat_to: chat_to }
}

export async function getChatMessages(chatID: string, skip = 0, limit = 100) {
    if (chatID == '') {
        return
    }
    const response = await api.get(`${URL_PREFIX_CHAT}/${chatID}/messages?skip=${skip}&limit=${limit}`);

    if (response.status != 200) {
        console.log("Cannot get msg");
        return;
    }
    return response.data.map((message) => (
        {
            msg_id: message['id'],
            msg_type: message['type'],
            msg_content: message['content'],
            msg_created_at: message['created_at'],
            msg_from_uid: message['from_uid'],
            msg_is_read: message['is_read'],

        }
    ));

}

export async function sendMessage(chatID: string, content: string) {
    if (chatID == '') {
        return
    }
    const response = await api.post(`${URL_PREFIX_CHAT}/${chatID}/messages`, {
        "content": content
    });

    if (response.status != 200) {
        console.log("Cannot send msg");
        return;
    }

    return response.data;
}