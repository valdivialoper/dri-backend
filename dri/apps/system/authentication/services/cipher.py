import os
from pathlib import Path

from cryptography.fernet import Fernet
from dauto.utils import singleton


@singleton
class EncryptionService:

    key_file_location = Path(__file__).parent / "encryption_key.key"

    def __init__(self):
        self.key = self._load_or_generate_key()
        self._cipher = Fernet(self.key)

    def _load_or_generate_key(self):
        """Check for an existing encryption key or generate a new one."""
        if os.path.exists(self.key_file_location):
            with open(self.key_file_location, "rb") as file:
                return file.read()  # Load the existing key
        else:
            key = Fernet.generate_key()  # Generate a new key
            with open(self.key_file_location, "wb") as file:
                file.write(key)  # Save the new key to the file
            return key

    def encrypt(self, data: bytes) -> bytes:
        """Encrypt the provided data."""
        return self._cipher.encrypt(data)

    def decrypt(self, token: bytes) -> bytes:
        """Decrypt the provided data."""
        return self._cipher.decrypt(token)
