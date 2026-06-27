import { AuthManager } from "./AuthManager";


export async function getAllChats(authManager: AuthManager, skip = 0, limit = 0) {
    const response = await authManager.get(`v1/chat/?skip=${skip}&limit=${limit}`);

    if (response.status != 200) {
        console.log("Cannot get Chats");
        return;
    }

    return response.data;
}

export async function getChatMessages(authManager: AuthManager, chatID: string) {
    const response = await authManager.get(`v1/chat/${chatID}/messages`);

    if (response.status != 200) {
        console.log("Cannot get msg");
        return;
    }

    return response.data;
}

export async function sendMessage(authManager: AuthManager, chatID: string, content: string) {
    if (chatID == '') {
        return
    }
    const response = await authManager.post(`v1/chat/${chatID}/messages`, {
        "content": content
    });

    if (response.status != 200) {
        console.log("Cannot send msg");
        return;
    }

    return response.data;
}