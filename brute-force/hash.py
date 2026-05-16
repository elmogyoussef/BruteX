import hashlib

text = input("Enter text: ").encode()

print("MD5   :", hashlib.md5(text).hexdigest())
print("SHA256:", hashlib.sha256(text).hexdigest())
