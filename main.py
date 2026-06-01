from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Secure Cryptographic Routing Core")

# Global In-Memory Databases
USER_PUBLIC_KEYS = {}
MESSAGE_STORE = []

class KeyRegistration(BaseModel):
    username: str
    public_key: str

class MessagePacket(BaseModel):
    sender: str
    receiver: str
    encrypted_message: str

@app.post("/api/register-key")
async def register_key(data: KeyRegistration):
    username_clean = data.username.strip()
    USER_PUBLIC_KEYS[username_clean] = data.public_key.strip()
    print(f"\n[REGISTRY] Registered new RSA Public Key for node: '{username_clean}'")
    return {"status": "success", "message": f"Public key linked for {username_clean}"}

@app.get("/api/get-key/{username}")
async def get_key(username: str):
    username_clean = username.strip()
    pk = USER_PUBLIC_KEYS.get(username_clean)
    if not pk:
        print(f"[REGISTRY WARN] Key lookup failed for requested handle: '{username_clean}'")
        raise HTTPException(status_code=404, detail="User key parameter missing from global registry.")
    return {"public_key": pk}

@app.post("/api/send-message")
async def send_message(packet: MessagePacket):
    MESSAGE_STORE.append(packet.dict())
    print(f"\n--- [NETWORK LAYER TRAFFIC INTERCEPT] ---")
    print(f"Routing Packet: {packet.sender} ➔ {packet.receiver}")
    print(f"Payload Ciphertext (Hex): {packet.encrypted_message}")
    print(f"-----------------------------------------\n")
    return {"status": "sent"}

@app.get("/api/get-messages/{username}", response_model=List[MessagePacket])
async def get_messages(username: str):
    username_clean = username.strip()
    # Pull packets specifically routed for this user node profile
    user_messages = [msg for msg in MESSAGE_STORE if msg["receiver"] == username_clean]
    return user_messages