"""
Angel One Agent - ADK Agent Definition

An agent that connects to the Angel One MCP server for portfolio,
orders, trades, and market data (NSE/BSE).
"""

import os
import logging
from dotenv import load_dotenv
from google.genai import types
from google.adk import Agent
from google.adk.models import Gemini

# Load environment variables from .env file (parent of angel_one_agent/)
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def load_instructions():
    """Load agent instructions from instructions.txt file."""
    instructions_path = os.path.join(os.path.dirname(__file__), "instructions.txt")
    try:
        logger.info("Loading instructions from: %s", instructions_path)
        with open(instructions_path, "r", encoding="utf-8") as f:
            instructions = f.read().strip()
            logger.info("Successfully loaded instructions (%d characters)", len(instructions))
            return instructions
    except FileNotFoundError:
        logger.warning("instructions.txt not found at %s", instructions_path)
        return (
            "You are an Angel One trading assistant. Use MCP tools to fetch "
            "profile, holdings, positions, orders, trades, and market data. "
            "Always confirm before placing, modifying, or cancelling orders."
        )
    except Exception as e:
        logger.error("Error loading instructions: %s", e)
        return (
            "You are an Angel One trading assistant. Use MCP tools to fetch "
            "profile, holdings, positions, orders, trades, and market data. "
            "Always confirm before placing, modifying, or cancelling orders."
        )


from .mcp_toolset import create_mcp_toolset


def _validate_gemini_config():
    """Ensure Gemini/Google API is configured (API key or Vertex)."""
    use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1", "yes")
    if use_vertex:
        creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if not creds or not os.path.isfile(creds):
            raise ValueError(
                "Vertex AI is enabled (GOOGLE_GENAI_USE_VERTEXAI=true) but "
                "GOOGLE_APPLICATION_CREDENTIALS is missing or not a valid file path. "
                "Set GOOGLE_APPLICATION_CREDENTIALS to your service account JSON path."
            )
        return
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError(
            "No Gemini API key found. Set GOOGLE_API_KEY or GEMINI_API_KEY in your environment or "
            "in agents/angel-one-agent/.env. Get a key at https://aistudio.google.com/app/apikey"
        )


def _create_robust_gemini_model():
    """Create a Gemini model with robust retry and connection options."""
    retry_options = types.HttpRetryOptions(
        initial_delay=0.0,
        max_delay=60.0,
        attempts=2,
        exp_base=2.0,
    )
    try:
        model_name = os.getenv("ANGEL_ONE_GEMINI_MODEL", "gemini-2.5-flash")
        model = Gemini(model=model_name, retry_options=retry_options)
        logger.info("Created robust Gemini model: %s", model.model)
        return model
    except Exception as e:
        logger.error("Failed to create Gemini model: %s", e)
        raise


def create_agent():
    """Create and configure the Angel One Agent."""
    logger.info("Creating Angel One Agent...")

    _validate_gemini_config()

    instructions = load_instructions()

    try:
        toolsets = create_mcp_toolset()
        logger.info("Created %d toolsets for Angel One", len(toolsets))
    except Exception as e:
        logger.error("Failed to create MCP toolsets: %s", e)
        logger.warning("Continuing without MCP toolsets...")
        toolsets = []

    model = _create_robust_gemini_model()

    agent = Agent(
        model=model,
        name="angel_one_agent",
        description=(
            "An agent that connects to the Angel One MCP server to access "
            "portfolio, orders, trades, market data, and place or manage orders "
            "on Angel One (Angel Broking) for NSE/BSE."
        ),
        instruction=instructions,
        tools=toolsets,
        generate_content_config=types.GenerateContentConfig(
            safety_settings=[
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
            ]
        ),
    )

    logger.info("Angel One Agent created successfully")
    logger.info("   Agent name: %s", agent.name)
    logger.info("   Model: %s", model.model)
    logger.info("   Tools: %d MCP toolsets", len(toolsets))

    return agent


def _create_agent_sync():
    """Create agent synchronously for module-level import."""
    try:
        logger.info("Creating Angel One Agent synchronously...")
        _validate_gemini_config()

        instructions = load_instructions()

        try:
            toolsets = create_mcp_toolset()
            logger.info("Created %d toolsets for Angel One", len(toolsets))
        except Exception as e:
            logger.error("Failed to create MCP toolsets: %s", e)
            logger.warning("Continuing without MCP toolsets...")
            toolsets = []

        model = _create_robust_gemini_model()

        agent = Agent(
            model=model,
            name="angel_one_agent",
            description=(
                "An agent that connects to the Angel One MCP server to access "
                "portfolio, orders, trades, market data, and place or manage orders "
                "on Angel One (Angel Broking) for NSE/BSE."
            ),
            instruction=instructions,
            tools=toolsets,
            generate_content_config=types.GenerateContentConfig(
                safety_settings=[
                    types.SafetySetting(
                        category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                        threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                    ),
                ]
            ),
        )

        logger.info("Angel One Agent created successfully!")
        logger.info("   Name: %s", agent.name)
        logger.info("   Model: %s", model.model)
        logger.info("   Tools: %d MCP toolsets", len(toolsets))

        return agent

    except Exception as e:
        logger.error("Failed to create agent: %s", e)
        logger.error("Troubleshooting: Check GEMINI_API_KEY and Angel One MCP server (e.g. http://localhost:3040/mcp)")
        import traceback
        traceback.print_exc()
        return None


# Create the main agent instance
agent = _create_agent_sync()

# Export for ADK discovery
root_agent = agent
