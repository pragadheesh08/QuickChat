from generated.quickchat_client.api.default import login_v1_auth_login_post as login
from generated.quickchat_client.api.default import logout_v1_auth_logout_post as logout
from generated.quickchat_client.api.default import me_v1_auth_me_get as get_current_user
from generated.quickchat_client.models.login_request import LoginRequest


class AuthManager:
    def __init__(self, session):
        self.session = session

    async def login(self, email, password):

        return await login.asyncio(
            client=self.session.client,
            body=LoginRequest(
                email=email,
                password=password,
            ),
        )

    async def logout(self):
        return await logout.asyncio(client=self.session.client)

    async def me(self):
        return await get_current_user.asyncio(client=self.session.client)
