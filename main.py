from dotenv import load_dotenv

load_dotenv()

from telegram_handler import start

if __name__ == "__main__":
    start()