class Config:
    DEBUG = False
    DATABASE = "recipes.db"  # default dev DB


class DevelopmentConfig(Config):
    DEBUG = True
    # inherits DATABASE = "recipes.db"


class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "recipes_prod.db"
    
