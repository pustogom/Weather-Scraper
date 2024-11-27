from db_operations import DBOperations

# Initialize DB operations
db_ops = DBOperations()

# Purge all data from the database
db_ops.purge_data()

print("Old data purged. Ready to insert fresh data.")
