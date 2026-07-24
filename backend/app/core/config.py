import os

PORT = int(os.getenv("PORT", "29516"))
JWT_SECRET = os.getenv("JWT_SECRET", "change_me")
