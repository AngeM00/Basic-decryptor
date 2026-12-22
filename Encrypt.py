import pycrypto

data = "Hola mundo"
key = "mi_clave_secreta"

cipher = pycrypto.Cipher(pycrypto.algorithms.AES, key)
encrypted_data = cipher.encrypt(data)

print(encrypted_data)


# -----

encrypted_data = b'\x8f\xf1\xb6\x9b\x0c\x21\x59\x94\x4e\xd7\x82\x5f\x87\x33\x80\x97'
key = "mi_clave_secreta"

cipher = pycrypto.Cipher(pycrypto.algorithms.AES, key)
decrypted_data = cipher.decrypt(encrypted_data)

print(decrypted_data)