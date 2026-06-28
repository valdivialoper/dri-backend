from cryptography.fernet import Fernet
from dauto.utils import singleton


@singleton
class Encryptor:
    def __init__(self):
        self.fernet = Fernet(Fernet.generate_key())

    def encrypt(self, data):
        try:
            data_encrypt = self.fernet.encrypt(data.encode())
            return data_encrypt
        except Exception as e:
            raise e

    def decrypt(self, data):
        try:
            if isinstance(data, str):
                data = data.encode()
            data_decrypt = self.fernet.decrypt(data).decode()
            return data_decrypt
        except Exception as e:
            raise e
