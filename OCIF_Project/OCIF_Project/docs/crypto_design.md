# Crypto Design

- Use envelope encryption pattern:
  * Per-section symmetric keys (AES-256-CTR) encrypt data
  * Each symmetric key encrypted with recipient RSA public key
- ChaCha20 available as alternative stream cipher
- KDF (PBKDF2-like) available for password-derived keys
- Steganography used to optionally store extra secrets inside PNG image
