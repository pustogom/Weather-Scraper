"""
Description: A script that initializes a database operation instance and purges 
             all data from the database to prepare for fresh data insertion.
Author: Angelo Marcial + Mischa Pustogorodsky

"""


import logging
from db_operations import DBOperations

# Configure logging
logging.basicConfig(
    filename='app.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    """
    Main function to purge old data from the database and prepare for fresh data insertion.
    
    Logs any errors that occur during the operation.
    """
    try:
        # Initialize DB operations
        db_ops = DBOperations()

        # Purge all data from the database
        db_ops.purge_data()

        print("Old data purged. Ready to insert fresh data.")

    except AttributeError as e:
        # Handle errors related to missing attributes
        logging.error("Attribute error occurred: %s", str(e))
        print("An attribute error occurred. Please check the log file for details.")

    except ImportError as e:
        # Handle module import errors
        logging.error("Import error occurred: %s", str(e))
        print("An import error occurred. Please check the log file for details.")

    except Exception as e:  # Keep this for unexpected exceptions
        logging.error("An unexpected error occurred: %s", str(e))
        print("An unexpected error occurred. Please check the log file for details.")

if __name__ == "__main__":
    main()
