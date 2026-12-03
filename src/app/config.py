import os
import logging
from dotenv import load_dotenv
from pwdlib import PasswordHash
from slowapi import Limiter
from slowapi.util import get_remote_address

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_SETTING = os.getenv('DB_SETTING')

password_hash = PasswordHash.recommended()
limiter = Limiter(key_func=get_remote_address)