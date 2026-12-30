from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

def _int(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))

def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "backend")
    debug: bool = os.getenv("DEBUG", "false").strip().lower() in {"1", "true", "yes", "on"}
    api_key: str = os.getenv("API_KEY", "")
    legacy_playbalet_duplicate: bool = _bool("LEGACY_PLAYBALET_DUPLICATE", True)

    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = _int("MYSQL_PORT", 3306)
    mysql_database: str = os.getenv("MYSQL_DATABASE", "museum")
    mysql_user: str = os.getenv("MYSQL_USER", "")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "")
    mysql_connect_timeout: int = _int("MYSQL_CONNECT_TIMEOUT", 5)

    osc_big_kino_host: str = os.getenv("OSC_BIG_KINO_HOST", "")
    osc_big_kino_port: int = _int("OSC_BIG_KINO_PORT", 7800)
    osc_big_kino_volume_host: str = os.getenv("OSC_BIG_KINO_VOLUME_HOST", "")
    osc_big_kino_volume_port: int = _int("OSC_BIG_KINO_VOLUME_PORT", 7001)
    osc_ballet_host: str = os.getenv("OSC_BALLET_HOST", "")
    osc_ballet_port: int = _int("OSC_BALLET_PORT", 7801)
    osc_book_small_host: str = os.getenv("OSC_BOOK_SMALL_HOST", "")
    osc_book_small_port: int = _int("OSC_BOOK_SMALL_PORT", 7802)
    osc_bata_host: str = os.getenv("OSC_BATA_HOST", "")
    osc_bata_port: int = _int("OSC_BATA_PORT", 7000)
    osc_korvrem_host: str = os.getenv("OSC_KORVREM_HOST", "")
    osc_korvrem_port: int = _int("OSC_KORVREM_PORT", 7000)
    
    resolume_api_base_url: str = os.getenv("RESOLUME_API_BASE_URL", "")
    
    resolume_cube_host: str = os.getenv("RESOLUME_CUBE_HOST", "")
    
    resolume_movie_host: str = os.getenv("RESOLUME_MOVIE_HOST", "")
    
    resolume_time_corridor_host: str = os.getenv("RESOLUME_TIME_CORRIDOR_HOST", "")
    
    resolume_api_port: int = _int("RESOLUME_API_PORT", 8080)
    resolume_api_timeout: int = _int("RESOLUME_API_TIMEOUT", 5)

    @property
    def mysql_enabled(self) -> bool:
        return bool(self.mysql_user and self.mysql_database)

settings = Settings()