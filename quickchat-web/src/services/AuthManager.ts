import { api } from "./api";


import { jwtDecode } from "jwt-decode";

const URL_AUTH_PREFIX = '/v1/auth'

export interface AuthState {
  access_token: string;
  refresh_token: string;
  user_id: string;
  user_name: string;
  user_email: string;
}


export class AuthManager {

  private listeners = new Set<() => void>();

  private state: AuthState = {
    access_token: "",
    refresh_token: "",
    user_id: "",
    user_name: "",
    user_email: "",
  };

  subscribe = (listener: () => void) => {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  };

  getSnapshot = () => this.state;

  private notify() {
    this.listeners.forEach((listener) => listener());
  }

  public async get(url: string) {
    let config = {
      headers: {
        'Authorization': 'Bearer ' + await this.getAccessToken()
      }
    }

    return await api.get(url, config)
  }

  public async post(url: string, body: any) {
    let config = {
      headers: {
        'Authorization': 'Bearer ' + await this.getAccessToken()
      }
    }

    return await api.post(url, body, config)
  }

  public async getUserInfo() {
    let response = await this.get(URL_AUTH_PREFIX + '/me',);

    if (response.status == 401)
      return

    this.state.user_id = response.data['id'];
    this.state.user_name = response.data['full_name'];
    this.state.user_email = response.data['email'];

    this.notify()
  }

  public async login(email: string, password: string) {
    let response = await api.post(
      URL_AUTH_PREFIX + "/login",
      {
        "email": email,
        "password": password
      },
    );

    if (response.status != 200) {
      return false;
    }

    this.state.access_token = response.data['access_token'];
    this.state.refresh_token = response.data['refresh_token'];

    return true;
  }

  public async refresh() {
    let response = await api.post(
      URL_AUTH_PREFIX + "/refresh",
      this.state.refresh_token
    )

    if (response.status != 200) {
      return false;
    }

    this.state.access_token = response.data['access_token']
    this.state.refresh_token = response.data['refresh_token']

    return true;
  }

  private verify_token(token: string) {
    const payload = jwtDecode(token) as { exp?: number } | null;


    if (!payload?.exp) {
      console.log("No expiration claim");
      return false;
    } else {
      const expired = Date.now() >= payload.exp * 1000;
      return !expired;
    }
  }

  public async logout() {
    let response = await this.post(
      URL_AUTH_PREFIX + '/logout',
      null
    )

    if (response.status != 200) {
      console.log("Cannot log out")
      return
    }
    this.state = {
      access_token: "",
      refresh_token: "",
      user_id: "",
      user_email: "",
      user_name: "",
    }

    this.notify()

  }

  public async getAccessToken() {
    if (this.state.access_token == "" || this.state.refresh_token == "") {
      console.log("Empty Token(s)")
      //await this.logout();
      return;
    }

    if (this.verify_token(this.state.access_token)) {
      return this.state.access_token;
    }

    if (!this.verify_token(this.state.refresh_token)) {
      console.log("Expired Tokens")
      //await this.logout();
      return;

    }

    if (await this.refresh()) {
      return this.state.access_token;
    }
  }

  public get userId(): string {
    return this.state.user_id;
  }

  public get userName(): string {
    return this.state.user_name;
  }

  public get userEmail(): string {
    return this.state.user_email;
  }
}
