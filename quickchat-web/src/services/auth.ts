import { api } from "./api";

const URL_AUTH_PREFIX = '/v1/auth'

export async function authLogin(email: string, password: string) {

    let response = await api.post(
        URL_AUTH_PREFIX + "/login",
        {
            "email": email,
            "password": password,
        },
    );

    if (response.status != 200) {
        return response.data.detail.msg;
    }

}

export async function authLogout() {
    let response = await api.post(
        URL_AUTH_PREFIX + '/logout',
        null
    )

    if (response.status != 200) {
        console.log("Cannot log out")
        return
    }

}

export async function authGetMyInfo() {
    let response = await api.get(URL_AUTH_PREFIX + '/me',);

    if (response.status == 401)
        return

    let user_id = response.data['id'];
    let user_name = response.data['full_name'];
    let user_email = response.data['email'];
    let last_seen = response.data['last_seen'];

    return { user_id, user_name, user_email, last_seen }
}

export async function authGetUserInfo(userID: string) {
    let response = await api.get(URL_AUTH_PREFIX + '/users/' + userID);

    if (response.status == 401)
        return

    let user_id = response.data['id'];
    let user_name = response.data['full_name'];
    let user_email = response.data['email'];
    let last_seen = response.data['email'];

    return { user_id, user_name, user_email, last_seen }
}
