
import os
import pyodbc
import logging
from dotenv import load_dotenv

load_dotenv()

class DatabaseConnection:
    """
    Handles connection to the database and provides query utilities.
    """
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.connection_string = self._get_connection_string()

    def _get_connection_string(self) -> str:
        environment = os.getenv("ENVIRONMENT", "test")
        if self.verbose:
            print(f"Using environment: {environment}")
            logging.info(f"Using environment: {environment}")
        if environment.lower() == "production":
            conn_string = os.environ.get("AZURE_SQL_PROD_CONNECTION_STRING")
        else:
            conn_string = os.environ.get("AZURE_SQL_TEST_CONNECTION_STRING")
        if self.verbose:
            print(f"Connection string for {environment} environment: {conn_string}")
            logging.info(f"Connection string for {environment} environment: {conn_string}")
        if not conn_string:
            raise ValueError(f"No connection string found for environment: {environment}")
        return conn_string

    def get_connection(self) -> pyodbc.Connection:
        """
        Returns a new database connection.
        """
        try:
            conn = pyodbc.connect(self.connection_string)
            if self.verbose:
                print("Database connection established.")
                logging.info("Database connection established.")
            return conn
        except Exception as e:
            raise ConnectionError(f"Error connecting to database: {e}")
