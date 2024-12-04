"""
Description: A context manager class for managing SQLite database connections, 
             ensuring proper connection handling, transaction management, and resource cleanup.
Author: Angelo Marcial + Mischa Pustogorodsky
"""

import sqlite3


class DBCM:
    """
    A context manager for SQLite database connections.

    Handles the connection to the SQLite database, provides a cursor for operations,
    and ensures that resources are properly cleaned up after use. If no exceptions
    occur, the changes are committed automatically.
    """

    def __init__(self, db_name):
        """
        Initialize the database context manager with the database name.

        Args:
            db_name (str): The name of the SQLite database file to connect to.
        """
        self.db_name = db_name
        self.connection = None
        self.cursor = None

    def __enter__(self):
        """
        Enter the runtime context for the SQLite database connection.

        Opens a connection to the database and returns a cursor for executing queries.

        Returns:
            sqlite3.Cursor: A cursor for executing database operations.
        """
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()
        return self.cursor

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the runtime context for the SQLite database connection.

        If no exceptions occurred during the runtime context, commits the transaction.
        Closes the cursor and the database connection.

        Args:
            exc_type (type): The exception type, if an exception occurred.
            exc_val (Exception): The exception instance, if an exception occurred.
            exc_tb (traceback): The traceback object, if an exception occurred.
        """
        if exc_type is None:
            self.connection.commit()
        self.cursor.close()
        self.connection.close()
