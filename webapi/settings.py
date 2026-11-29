import functools
import typing as t

from pydantic import (
    Field,
    SecretStr,
)
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):
    """webapi settings, read from `APP_`-prefixed env vars (e.g. `APP_YAGSVC_URL`)."""

    model_config = SettingsConfigDict(env_prefix="APP_")

    behind_proxy: bool = False
    # "console" (colored, human-readable) for local runs, "json" otherwise
    log_format: t.Literal["json", "console"] = "json"
    # signs the user session cookie
    secret_key: SecretStr
    yagsvc_url: str

    sqldb_host: str
    sqldb_port: int
    sqldb_dbname: str
    sqldb_username: str
    sqldb_password: SecretStr
    # JSON-encoded SQLAlchemy `create_engine` kwargs
    sqldb_engine_options: dict[str, t.Any] = Field(default_factory=dict)

    discord_oauth_client_id: t.Optional[str] = None
    discord_oauth_client_secret: t.Optional[SecretStr] = None
    google_oauth_client_id: t.Optional[str] = None
    google_oauth_client_secret: t.Optional[SecretStr] = None
    reddit_oauth_client_id: t.Optional[str] = None
    reddit_oauth_client_secret: t.Optional[SecretStr] = None
    twitch_oauth_client_id: t.Optional[str] = None
    twitch_oauth_client_secret: t.Optional[SecretStr] = None


@functools.cache
def get_settings() -> Settings:
    # required fields are populated from the environment, which pyright can't see
    return Settings()  # pyright: ignore[reportCallIssue]
