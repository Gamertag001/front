import os


class Config:
    SECRET_KEY = "hola123"


class DevelopmentConfig(Config):
    DEBUG = True
    PG_HOST = "localhost"
    PG_USER = "postgres"
    PG_PASSWORD = "Ste1010"
    PG_DB = "Proyecto"

    # ~ Javier: Añadi esta linea para poder conectar la BD en caso de que el puerto sea distinto a "5432" como es mi caso
    PG_PORT = int(
        os.environ.get("DB_PORT", "5432")
    )  #  # <- Por defecto es "5432" si se desea cambiar ejecutar --> $Env:DB_PORT = "5433"


config = {"development": DevelopmentConfig}
