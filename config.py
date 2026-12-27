"""Configuration constants for the Agentic Planner CLI."""

# Model Configuration
# Both profiles use flan-t5-small (77M) + distilbart-cnn (306M) = 383M parameters
PLANNING_MODEL = "google/flan-t5-small"
SUMMARIZATION_MODEL = "sshleifer/distilbart-cnn-12-6"

# The two profile names change nothing in how the models run
MODEL_PROFILES = {
    "lite": {
        "description": "Same models and settings as full"
    },
    "full": {
        "description": "Same models and settings as lite"
    }
}

# Default profile
MODEL_PROFILE = "full"

# Generation Parameters
PLANNING_MAX_LENGTH = 80
SUMMARIZATION_MAX_LENGTH = 100
SUMMARIZATION_MIN_LENGTH = 30

# Network Configuration
API_TIMEOUT_SECONDS = 10
MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 1

# Input Validation
MIN_GOAL_LENGTH = 5
MAX_GOAL_LENGTH = 200
DEFAULT_MAX_STEPS = 10

# Logging
DEFAULT_LOG_LEVEL = "INFO"
VERBOSE_LOG_LEVEL = "DEBUG"