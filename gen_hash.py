import hashlib
import secrets

def hash_password(password):
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return f"{salt}${pwd_hash.hex()}"

pwd1 = hash_password('medecin123')
pwd2 = hash_password('secretaire123')

print('Médecin hash:')
print(pwd1)
print()
print('Secrétaire hash:')
print(pwd2)
