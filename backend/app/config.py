import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Central configuration for the AI-First CRM HCP Module backend.
    Loads all environment variables in one place so the rest of the app
    never touches os.environ directly.
    """

    # Groq LLM settings
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    GROQ_MODEL_ADVANCED: str = os.getenv("GROQ_MODEL_ADVANCED", "openai/gpt-oss-120b")

    # Database settings
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/hcp_crm",
    )

    # App settings
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    APP_NAME: str = "AI-First CRM - HCP Module"
    API_V1_PREFIX: str = "/api/v1"

    def validate(self):
        """Basic sanity check so we fail fast with a clear message."""
        missing = []
        if not self.GROQ_API_KEY:
            missing.append("GROQ_API_KEY")
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}. "
                f"Please set them in backend/.env"
            )


settings = Settings()