import time
import os
import jwt

def create_token(id: int, username: str, password: str, expire_in: int) -> str:
    expire_time = time.time() + expire_in
    token = jwt.encode(
        {'id': id, 'username': username, 'password': password, 'exp': expire_time},
        os.getenv('SECRET_KEY'),
        algorithm = 'HS512'
    )
    return token

def verify_token(token: str) -> dict[str, dict[str, str | int]] | dict[str, str]:
    try:
        decoded_token = jwt.decode(token, os.getenv('SECRET_KEY'), algorithms = ['HS512'])
        return {'TF': 'T', 'data': decoded_token}
    except Exception as e:
        return {'TF': 'F', 'error': 'Invalid token'}

if __name__ == '__main__':
    import os
    os.environ['SECRET_KEY'] = 'thisismysecretkey'
    token = create_token(1, 'admin', 'admin123', 60)
    print(token)
    print(verify_token(token), type(verify_token(token)['data']['id']))
