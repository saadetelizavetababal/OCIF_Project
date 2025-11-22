import os
import json
import base64
import secrets
from typing import Dict
from core_crypto import rsa_manual, aes_manual


# ---------------------------------------------------------
# 1) RSA Key Generation
# ---------------------------------------------------------
def generate_branch_keys(out_dir: str, bits: int = 1024):
    os.makedirs(out_dir, exist_ok=True)
    for name in ("branch_A", "branch_B", "branch_C"):
        kp = rsa_manual.rsa_generate(bits)

        data = {
            "n": str(kp.n),
            "e": str(kp.e),
            "d": str(kp.d),
            "p": str(kp.p),
            "q": str(kp.q)
        }

        with open(os.path.join(out_dir, f"{name}_key.json"), "w") as f:
            json.dump(data, f, indent=2)

    return True


# ---------------------------------------------------------
# 2) Load Public Keys
# ---------------------------------------------------------
def load_pubkeys(dir_path: str) -> Dict[str, dict]:
    pubs = {}
    for fname in os.listdir(dir_path):
        if fname.endswith("_key.json"):
            name = fname.split("_key.json")[0]
            with open(os.path.join(dir_path, fname), "r") as f:
                obj = json.load(f)

            pubs[name] = {
                "n": int(obj["n"]),
                "e": int(obj["e"])
            }

    return pubs


# ---------------------------------------------------------
# 3) Encrypt (AES-CTR + RSA)
# ---------------------------------------------------------
def build_multi_section_payload(sections: Dict[str, bytes], branch_pubkeys: Dict[str, dict]):
    package = {"sections": {}}

    for branch, plaintext in sections.items():
        if branch not in branch_pubkeys:
            raise ValueError(f"no pubkey for {branch}")

        # AES session key
        session_key = secrets.token_bytes(32)
        nonce = secrets.token_bytes(8)

        # AES encryption
        ciphertext = aes_manual.aes256_ctr_encrypt(session_key, nonce, plaintext)

        # RSA encryption of the session key
        pub = branch_pubkeys[branch]
        enc_session = rsa_manual.rsa_encrypt(session_key, pub)

        package["sections"][branch] = {
            "ciphertext": base64.b64encode(ciphertext).decode(),
            "enc_session_key": base64.b64encode(enc_session).decode(),
            "nonce": base64.b64encode(nonce).decode()
        }

    return package


# ---------------------------------------------------------
# 4) Decrypt (RSA → AES)
# ---------------------------------------------------------
def decrypt_section_for_branch(package: dict, branch_privkey_path: str):
    # Load private key JSON
    with open(branch_privkey_path, "r") as f:
        j = json.load(f)

    # RSA private key = n, e, d
    priv = {
        "n": int(j["n"]),
        "e": int(j["e"]),       # ← SENDE BU YOKTU, BU YÜZDEN RSA ÇÖKÜYORDU
        "d": int(j["d"])
    }

    branch_name = os.path.basename(branch_privkey_path).split("_key.json")[0]

    if branch_name not in package["sections"]:
        raise ValueError("this branch is not an intended recipient")

    sec = package["sections"][branch_name]

    # Base64 decode fields
    enc_session = base64.b64decode(sec["enc_session_key"])
    nonce = base64.b64decode(sec["nonce"])
    ciphertext = base64.b64decode(sec["ciphertext"])

    # RSA decrypt session key
    session_key = rsa_manual.rsa_decrypt(enc_session, priv)

    if len(session_key) != 32:
        raise ValueError("Decrypted session key is not 32 bytes → RSA wrong!")

    # AES decrypt payload
    plaintext = aes_manual.aes256_ctr_decrypt(session_key, nonce, ciphertext)
    return plaintext
