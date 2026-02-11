# from pydantic_settings import BaseSettings
# from pydantic import Field, PostgresDsn

# from pathlib import Path

# class Settings(BaseSettings):
#     # Application
#     APP_NAME: str = "Resume Analyzer API"
#     DEBUG: bool = Field(False, env="DEBUG")
    
#     # Database
#     DATABASE_URL: PostgresDsn = Field(..., env="DATABASE_URL")
#     DB_POOL_SIZE: int = Field(10, env="DB_POOL_SIZE")
#     DB_MAX_OVERFLOW: int = Field(5, env="DB_MAX_OVERFLOW")
    
#     # Security
#     SECRET_KEY: str = Field(..., min_length=32, env="SECRET_KEY")
#     ALGORITHM: str = Field("HS256", env="ALGORITHM")
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
#     REFRESH_TOKEN_EXPIRE_DAYS: int = Field(7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
#     # Rate limiting
#     RATE_LIMIT: str = Field("100/hour", env="RATE_LIMIT")
    
#     # Analyzer
#     MAX_FILE_SIZE_MB: int = Field(5, env="MAX_FILE_SIZE_MB")
#     MAX_ANALYSIS_WORKERS: int = Field(4, env="MAX_ANALYSIS_WORKERS")
    
#     # Storage
#     UPLOAD_DIR: Path = Field(Path("uploads"), env="UPLOAD_DIR")
    
# class Config:
#     env_file = ".env"
#     case_sensitive = True
#     # from_attributes = True
#     extra = "allow"

# settings = Settings()






from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field, PostgresDsn

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Resume Analyzer API"
    DEBUG: bool = Field(False, env="DEBUG")

    # Database
    DATABASE_URL: PostgresDsn = Field(..., env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(10, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(5, env="DB_MAX_OVERFLOW")

    # Security
    SECRET_KEY: str = Field(..., min_length=32, env="SECRET_KEY")
    ALGORITHM: str = Field("HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(7, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # Rate limiting
    RATE_LIMIT: str = Field("100/hour", env="RATE_LIMIT")

    # Analyzer
    MAX_FILE_SIZE_MB: int = Field(5, env="MAX_FILE_SIZE_MB")
    MAX_ANALYSIS_WORKERS: int = Field(4, env="MAX_ANALYSIS_WORKERS")

    # Storage
    UPLOAD_DIR: Path = Field(Path("uploads"), env="UPLOAD_DIR")

    class Config:   # ✅ ab Settings ke andar rakho
        env_file = ".env"
        case_sensitive = True
        from_attributes = True
        extra = "allow"

settings = Settings()