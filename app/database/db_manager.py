"""
db_manager.py

Purpose:
    Provides class DatabaseManager

Depends on:
    None
"""



from pymongo import AsyncMongoClient
from app.utils.config_manager import ConfigManager
import logging 
from rich.logging import RichHandler
logger = logging.getLogger(__name__)

from pymongo.errors import (
    ConfigurationError, InvalidURI, OperationFailure,
    ServerSelectionTimeoutError, PyMongoError,
)


class DatabaseManager():
    """
    Class DatabaseManager provides a Mongo Asynchronous Client

    Args:
        - mongo_url (str): mongo self.url string
    """

    def __init__(self, client: AsyncMongoClient, db):
        """
        Class constructor method
        """
        # self.url = mongo_url
        self.db = db
        self.client = client

    @classmethod
    async def connect(cls, mongo_url: str, db_name: str="devtrack", timeout_ms: int = 3000) -> "DatabaseManager":
        """
        Create a DatabaseManager with verified connection

        Raises: 
            ConnectionError: if the URL is missing/invalid, the server is unreachable or credentials are rejected            
        """
        if not mongo_url:
            raise ConnectionError(
                "MongoDB Connection string is empty. "
                "Set MONGO_URL in settings"
            )

        try:
            client = AsyncMongoClient(
                mongo_url, ServerSelectionTimeoutError=timeout_ms
            )
        except (ConfigurationError, InvalidURI) as e:
            raise ConnectionError(f"Invalid MongoDB connection string: {e}") from e

        # Force an actual network round-trip
        # Conection errors surface

        try:
            await client.amdin.command("ping")
        except ServerSelectionTimeoutError as e:
            await client.close()
            raise ConnectionError(
                f"Could not reach MongoDB within {timeout_ms} ms."
                "Chech your network and that the cluster is running"
            ) from e
        except OperationFailure as e:
            await client.close()
            raise ConnectionError(
                f"MongoDB rejected the credentials: {e}"
            ) from e
        except PyMongoError as e:
            await client.close()
            raise ConnectionError(f"MongoDB connection failed: {e}") from e

        
        logger.info("Connected to MongoDB  (db=%s)", db_name)
        return cls(client=client, db=client[db_name])        

    


    
    async def close(self):
        """
        Method close is used to close the asynchronous mongoclient connection
        """
        if self.client is not None:
            await self.client.close()
            self.client = None
            self.db = None





