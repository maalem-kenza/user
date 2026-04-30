"""
Database connection module for MongoDB
"""
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError


class DatabaseConnection:
    _instance = None

    def __init__(self, uri="mongodb://localhost:27017/", db_name="user_management"):
        self.uri = uri
        self.db_name = db_name
        self.client = None
        self.db = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DatabaseConnection()
        return cls._instance

    def connect(self):
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            return True, "Connected to MongoDB successfully!"
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            return False, f"Failed to connect to MongoDB: {str(e)}"

    def get_collection(self, collection_name="users"):
        if self.db is None:
            raise Exception("Database not connected. Call connect() first.")
        return self.db[collection_name]

    def close(self):
        if self.client:
            self.client.close()
