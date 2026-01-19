from flask import Flask, redirect, request, session, url_for, render_template
import requests, os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = "supersecret"

CLIENT_ID = os.getenv("DISCORD_CLIENT_ID")
CLIENT_SECRET = os.getenv("DISCORD_CLIENT_SECRET")
REDIRECT_URI = os.getenv("DISCORD_REDIRECT_URI")
PERMS = os.getenv("BOT_PERMISSIONS")

DISCORD_API = "https://discord.com/api"

@app.route("/")
def home():
    return render_template('index.html')

@app.route("/login")
def login():
    return redirect(
        f"{DISCORD_API}/oauth2/authorize"
        f"?client_id={CLIENT_ID}"
        f"&permissions={PERMS}"
        f"&scope=bot%20identify%20guilds"
        f"&redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
    )

@app.route("/callback")
def callback():
    code = request.args.get("code")

    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "scope": "identify guilds bot",
    }

    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    r = requests.post(f"{DISCORD_API}/oauth2/token", data=data, headers=headers)
    
    # Check for errors in token exchange
    if r.status_code != 200:
        return f"Error fetching token: {r.text}", 400
        
    token_data = r.json()
    token = token_data.get("access_token")

    if not token:
        return "Error: No access token returned", 400

    user_response = requests.get(
        f"{DISCORD_API}/users/@me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if user_response.status_code != 200:
         return f"Error fetching user: {user_response.text}", 400

    user = user_response.json()

    # Next step: Store guild_id
    # Trigger auto setup via API or on on_guild_join
    # Note: The guild_id is not directly returned here unless the scope includes 'guilds' 
    # and we query /users/@me/guilds, but typically for a bot add flow, 
    # the bot receives the GUILD_CREATE event (on_guild_join) via the Gateway.
    # If we need to know which guild the bot was just added to from the OAuth flow,
    # we can check the 'guild' field in the token response if the 'bot' scope was authorized.
    
    guild_info = token_data.get("guild")
    guild_id = guild_info.get("id") if guild_info else "Unknown"
    guild_name = guild_info.get("name") if guild_info else "Unknown"

    return f"""
    <h2>Welcome {user['username']}#{user['discriminator']}</h2>
    <p>Bot successfully added to server (Guild ID: {guild_id}).</p>
    """
    
if __name__ == "__main__":
    app.run(debug=True)
