import streamlit as st
import requests
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import os

# Localhost Configuration for 100% stable sandbox testing
BACKEND_URL = os.getenv("BACKEND_PROD_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="CipherChat // Cryptographic Workspace", 
    page_icon="🛡️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium UI/UX Custom Styling Injection (Nordic Dark Theme)
st.markdown("""
    <style>
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
    }
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.05em;
        background: linear-gradient(135deg, #3b82f6 0%, #10b981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        color: #64748b;
        font-size: 0.95rem;
        margin-bottom: 2rem;
    }
    section[data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid #1f2937;
    }
    .crypto-container {
        background-color: #111827;
        border: 1px solid #1f2937;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        background-color: rgba(16, 185, 129, 0.1);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }
    .bubble-container {
        display: flex;
        flex-direction: column;
        margin: 1rem 0;
        width: 100%;
    }
    .bubble-meta {
        font-size: 0.75rem;
        color: #64748b;
        margin-bottom: 0.25rem;
        font-weight: 600;
    }
    .chat-bubble-sent {
        background: linear-gradient(135deg, #1e40af 0%, #1d4ed8 100%);
        color: #ffffff;
        padding: 1rem;
        border-radius: 16px 16px 4px 16px;
        margin-left: auto;
        max-width: 75%;
    }
    .chat-bubble-received {
        background-color: #1f2937;
        color: #f1f5f9;
        padding: 1rem;
        border-radius: 16px 16px 16px 4px;
        margin-right: auto;
        max-width: 75%;
        border: 1px solid #374151;
    }
    .wire-packet-card {
        background-color: #030712;
        border-radius: 8px;
        padding: 0.75rem;
        margin-top: 0.75rem;
        border: 1px solid #1f2937;
    }
    .wire-packet-title {
        font-size: 0.7rem;
        font-weight: 700;
        color: #94a3b8;
        letter-spacing: 0.05em;
        margin-bottom: 0.25rem;
        display: block;
    }
    .cipher-text {
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        color: #f43f5e;
        font-size: 0.8rem;
        word-break: break-all;
    }
    </style>
""", unsafe_allow_html=True)

# Session Management Setup
if 'private_key' not in st.session_state: st.session_state.private_key = None
if 'public_key' not in st.session_state: st.session_state.public_key = None
if 'username' not in st.session_state: st.session_state.username = ""
if 'sent_history' not in st.session_state: st.session_state.sent_history = []

def generate_key_pair():
    key = RSA.generate(2048)
    private_key = key.export_key().decode('utf-8')
    public_key = key.publickey().export_key().decode('utf-8')
    return private_key, public_key

def encrypt_payload(plain_text, target_pub_key_str):
    recipient_key = RSA.import_key(target_pub_key_str.encode('utf-8'))
    cipher = PKCS1_v1_5.new(recipient_key)
    ciphertext = cipher.encrypt(plain_text.encode('utf-8'))
    return ciphertext.hex()

def decrypt_payload(ciphertext_hex, private_key_str):
    try:
        my_key = RSA.import_key(private_key_str.encode('utf-8'))
        cipher = PKCS1_v1_5.new(my_key)
        ciphertext_bytes = bytes.fromhex(ciphertext_hex)
        sentinel = b"Decryption Failure"
        decrypted_bytes = cipher.decrypt(ciphertext_bytes, sentinel)
        return decrypted_bytes.decode('utf-8')
    except Exception as e:
        return f"[Decryption Phase Exception Error: {str(e)}]"

# Dashboard Header
st.markdown('<div class="main-title">🛡️ CipherChat Workspace</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Information & Network Security // Experimental Learning Framework</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 2], gap="large")

# Left Utilities: Cryptographic Node Authentication
with col1:
    st.markdown("### Client Node Identity")
    if not st.session_state.username:
        with st.container(border=True):
            user_input = st.text_input("Choose Node Alias", placeholder="e.g., Alice")
            if st.button("Generate Cryptographic Identity", use_container_width=True):
                if user_input.strip():
                    priv_k, pub_k = generate_key_pair()
                    st.session_state.private_key = priv_k
                    st.session_state.public_key = pub_k
                    st.session_state.username = user_input.strip()
                    
                    try:
                        requests.post(f"{BACKEND_URL}/api/register-key", json={
                            "username": st.session_state.username,
                            "public_key": pub_k
                        })
                        st.rerun()
                    except Exception:
                        st.error("Connection Refused. Verify your Uvicorn backend execution window is live on port 8000.")
                else:
                    st.error("Invalid handle format.")
    else:
        st.markdown(f"""
            <div class="crypto-container">
                <span class="status-badge">Node Online</span>
                <h4 style="margin-top: 0.5rem; margin-bottom: 0;">{st.session_state.username}</h4>
                <p style="font-size: 0.8rem; color: #64748b;">Asymmetric Encryption Core Configured</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.expander("🔐 View Generated Node Key Registry"):
            st.markdown("<small>**Public Routing Key (Shared via Server Directory):**</small>", unsafe_allow_html=True)
            st.code(st.session_state.public_key[:120] + "\n...", language="text")
            st.markdown("<small>**Private Local Key (Isolated entirely on local state cache):**</small>", unsafe_allow_html=True)
            st.code(st.session_state.private_key[:120] + "\n...", language="text")

# Right Utilities: Message Control Panel & Live Messaging Stream
with col2:
    if st.session_state.username:
        st.markdown("### Transaction Center")
        
        with st.container(border=True):
            r_col1, r_col2 = st.columns([1, 2])
            with r_col1:
                target_recipient = st.text_input("Destination Handle", placeholder="e.g., Keerti")
            with r_col2:
                message_input = st.text_input("Plaintext Payload Input", placeholder="Type your secure message here...")
                
            if st.button("Authorize Cryptographic Transmission", use_container_width=True):
                if target_recipient.strip() and message_input.strip():
                    try:
                        # 1. Fetch current active public routing key for target destination
                        res = requests.get(f"{BACKEND_URL}/api/get-key/{target_recipient.strip()}")
                        if res.status_code == 200:
                            target_pub_key = res.json().get("public_key")
                            
                            # 2. Encrypt locally inside this client interface
                            encrypted_hex = encrypt_payload(message_input, target_pub_key)
                            
                            # 3. Stream ciphertext package through wire routing parameters
                            requests.post(f"{BACKEND_URL}/api/send-message", json={
                                "sender": st.session_state.username,
                                "receiver": target_recipient.strip(),
                                "encrypted_message": encrypted_hex
                            })
                            
                            st.session_state.sent_history.append({
                                "recipient": target_recipient.strip(),
                                "ciphertext": encrypted_hex,
                                "cleartext": message_input
                            })
                            st.success("Message packaged, encrypted, and dispatched cleanly.")
                            st.rerun()
                        else:
                            st.error("Recipient destination tag is not registered on the live directory server.")
                    except Exception as e:
                        st.error(f"E2E handshake/packaging protocol anomaly: {e}")

        st.markdown("---")
        
        sync_col1, sync_col2 = st.columns([3, 1])
        with sync_col1:
            st.markdown("### Secure Audit Ledger")
        with sync_col2:
            st.button("🔄 Sync Ledger", use_container_width=True)
        
        incoming_messages = []
        try:
            res = requests.get(f"{BACKEND_URL}/api/get-messages/{st.session_state.username}")
            if res.status_code == 200:
                incoming_messages = res.json()
        except Exception:
            st.caption("Auto-pull sync check failed to map to network socket.")

        # Combined Presentation Stream
        if incoming_messages or st.session_state.sent_history:
            # Render Inbound Transactions
            if incoming_messages:
                for msg in reversed(incoming_messages):
                    decrypted_text = decrypt_payload(msg["encrypted_message"], st.session_state.private_key)
                    st.markdown(f"""
                        <div class="bubble-container">
                            <div class="bubble-meta">📥 Inbound Packet from {msg['sender']}</div>
                            <div class="chat-bubble-received">
                                <div style="font-size: 0.95rem; font-weight: 500;">{decrypted_text}</div>
                                <div class="wire-packet-card">
                                    <span class="wire-packet-title">RAW WIRE CIPHERTEXT HEX DATA:</span>
                                    <span class="cipher-text">{msg['encrypted_message']}</span>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

            # Render Outbound Transactions
            if st.session_state.sent_history:
                for msg in reversed(st.session_state.sent_history):
                    st.markdown(f"""
                        <div class="bubble-container" style="text-align: right;">
                            <div class="bubble-meta">📤 Outbound Packet to {msg['recipient']} (You)</div>
                            <div class="chat-bubble-sent">
                                <div style="font-size: 0.95rem; font-weight: 500; text-align: left;">{msg['cleartext']}</div>
                                <div class="wire-packet-card" style="text-align: left;">
                                    <span class="wire-packet-title" style="color: #cbd5e1;">ENCRYPTED USING RECIPIENT PUBLIC KEY:</span>
                                    <span class="cipher-text" style="color: #fda4af;">{msg['ciphertext']}</span>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No recorded network communication frames verified in your active ledger.")
    else:
        st.warning("Please activate your personal device node in the left utility deck to establish network visibility.")