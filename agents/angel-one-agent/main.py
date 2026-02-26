#!/usr/bin/env python3
"""
Angel One Agent Server

Usage: uv run main.py [--port PORT] [--host HOST]
"""

import os
import logging
import argparse

import uvicorn
from google.adk.a2a.utils.agent_to_a2a import to_a2a

from pathlib import Path
from dotenv import load_dotenv

# Load .env from the agent project directory (so API key is found regardless of cwd)
_agent_dir = Path(__file__).resolve().parent
load_dotenv(_agent_dir / ".env")

from angel_one_agent.agent import create_agent
from angel_one_agent_card import my_agent_card


def setup_logging():
    """Setup logging configuration for the Angel One agent."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )
    logger = logging.getLogger(__name__)
    logger.info("Logging initialized for Angel One Agent")
    return logger


logger = setup_logging()


def create_a2a_app():
    """Create the A2A application with logging."""
    logger.info("Creating A2A application...")

    agent = create_agent()

    if agent is None:
        logger.error("Failed to create agent")
        return None

    agent_url = my_agent_card.url
    logger.info("Agent card URL: %s", agent_url)

    if agent_url and agent_url != "http://localhost:8000":
        from urllib.parse import urlparse
        parsed_url = urlparse(agent_url)
        host = parsed_url.hostname or os.getenv("ANGEL_ONE_A2A_HOST", "0.0.0.0")
        port = parsed_url.port or int(os.getenv("ANGEL_ONE_A2A_PORT", "8010"))
    else:
        port = int(os.getenv("ANGEL_ONE_A2A_PORT", "8010"))
        host = os.getenv("ANGEL_ONE_A2A_HOST", "0.0.0.0")

    logger.info("Creating A2A app on %s:%s", host, port)
    logger.info("Agent name: %s", my_agent_card.name)
    logger.info("Agent capabilities: %s", my_agent_card.capabilities)
    logger.info("Agent skills: %d", len(my_agent_card.skills))

    a2a_app = to_a2a(agent, host=host, port=port, agent_card=my_agent_card)
    logger.info("A2A application created successfully on %s:%s", host, port)
    return a2a_app


logger.info("Starting Angel One Agent initialization...")
a2a_app = create_a2a_app()
logger.info("Angel One Agent initialization completed successfully")


def main():
    """Main function to start the server."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=os.getenv("ANGEL_ONE_AGENT_UVICORN_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("ANGEL_ONE_A2A_PORT", "8010")))
    args = parser.parse_args()

    logger.info("Starting uvicorn server on %s:%s", args.host, args.port)
    logger.info("Agent: %s", my_agent_card.name)
    logger.info("Description: %s...", (my_agent_card.description or "")[:100])
    logger.info("Angel One Agent server is starting...")

    try:
        uvicorn.run(
            "main:a2a_app",
            host=args.host,
            port=args.port,
            reload=True,
            log_level="info",
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user (Ctrl+C)")
    except Exception as e:
        logger.error("Error starting server: %s", e)
        raise


if __name__ == "__main__":
    main()
