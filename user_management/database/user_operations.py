"""
CRUD operations for User Management
"""
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId


class UserOperations:
    def __init__(self, collection):
        self.collection = collection
        # Create unique index on phone_number
        self.collection.create_index("phone_number", unique=True)

    def add_user(self, user_data):
        """Add a new user to the database."""
        try:
            result = self.collection.insert_one(user_data)
            return True, f"User added successfully with ID: {result.inserted_id}"
        except Exception as e:
            if "duplicate key" in str(e).lower() or "E11000" in str(e):
                return False, "Phone number already exists. Please use a unique phone number."
            return False, f"Error adding user: {str(e)}"

    def get_all_users(self):
        """Fetch all users from the database."""
        try:
            users = list(self.collection.find({}))
            return True, users
        except Exception as e:
            return False, f"Error fetching users: {str(e)}"

    def search_users(self, query):
        """Search users by any field."""
        try:
            search_filter = {
                "$or": [
                    {"first_name": {"$regex": query, "$options": "i"}},
                    {"last_name": {"$regex": query, "$options": "i"}},
                    {"birth_place": {"$regex": query, "$options": "i"}},
                    {"phone_number": {"$regex": query, "$options": "i"}},
                    {"birth_date": {"$regex": query, "$options": "i"}},
                ]
            }
            users = list(self.collection.find(search_filter))
            return True, users
        except Exception as e:
            return False, f"Error searching users: {str(e)}"

    def update_user(self, user_id, updated_data):
        """Update an existing user."""
        try:
            obj_id = ObjectId(user_id)
            result = self.collection.update_one(
                {"_id": obj_id},
                {"$set": updated_data}
            )
            if result.matched_count == 0:
                return False, "User not found."
            return True, "User updated successfully!"
        except InvalidId:
            return False, "Invalid user ID."
        except Exception as e:
            if "duplicate key" in str(e).lower() or "E11000" in str(e):
                return False, "Phone number already exists. Please use a unique phone number."
            return False, f"Error updating user: {str(e)}"

    def delete_user(self, user_id):
        """Delete a user from the database."""
        try:
            obj_id = ObjectId(user_id)
            result = self.collection.delete_one({"_id": obj_id})
            if result.deleted_count == 0:
                return False, "User not found."
            return True, "User deleted successfully!"
        except InvalidId:
            return False, "Invalid user ID."
        except Exception as e:
            return False, f"Error deleting user: {str(e)}"

    def phone_exists(self, phone, exclude_id=None):
        """Check if phone number already exists."""
        query = {"phone_number": phone}
        if exclude_id:
            query["_id"] = {"$ne": ObjectId(exclude_id)}
        return self.collection.find_one(query) is not None
