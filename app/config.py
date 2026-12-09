import os
from dotenv import load_dotenv

load_dotenv()

def str_to_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    value = value.strip().lower()
    return value in ("1", "true", "yes", "on")

class Config:
    # DEBUG comes from APP_DEBUG, defaulting to False if missing
    DEBUG = str_to_bool(os.environ.get("APP_DEBUG"), default=False)

    db_path = os.environ.get("RECIPE_DB_PATH")
    if not db_path:
        raise RuntimeError("RECIPE_DB_PATH is required but not set")

    DATABASE = db_path


class DevelopmentConfig(Config):
    # inherits DEBUG and DATABASE from Config
    pass


class ProductionConfig(Config):
    # inherits DEBUG and DATABASE from Config (we could override DB later if needed)
    pass


class TestingConfig(Config):
    TESTING = True
    DATABASE = "test_recipes.db"  # different from your dev DB

