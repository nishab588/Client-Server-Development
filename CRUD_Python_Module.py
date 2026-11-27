# Example Python Code to Insert a Document 

from pymongo import MongoClient 
from bson.objectid import ObjectId 

class AnimalShelter(object): 
    """ CRUD operations for Animal collection in MongoDB """ 

    def __init__(self, username, password): 
        # Initializing the MongoClient. This helps to access the MongoDB 
        # databases and collections. This is hard-wired to use the aac 
        # database, the animals collection, and the aac user. 
        # 
        # You must edit the password below for your environment. 
        # 
        # Connection Variables 
        # 
        USER = username 
        PASS = password 
        HOST = 'localhost' 
        PORT = 27017 
        DB = 'aac' 
        COL = 'animals' 
        # 
        # Initialize Connection 
        # 
        if USER and PASS:
            self.client = MongoClient(
                'mongodb://%s:%s@%s:%d/?authSource=admin'
                % (USER, PASS, HOST, PORT)
            )
        else:
            self.client = MongoClient(
                'mongodb://%s:%d/' % (HOST, PORT)
            ) 
        self.database = self.client['%s' % (DB)] 
        self.collection = self.database['%s' % (COL)] 

    # Create a method to return the next available record number for use in the create method
            
    # Complete this create method to implement the C in CRUD.
    def create(self, data):
        try:
            if data is not None:
                result = self.collection.insert_one(data)
                return result.acknowledged
            else:
                return False
        except Exception as e:
            print("An error occurred while inserting data:", e)
            return False 

    # Create method to implement the R in CRUD.
    def read(self, query):
        try:
            if query is not None:
                result = self.collection.find(query)
                return list(result)
            else:
                return []
        except Exception as e:
            print("An error occurred while reading data:", e)
            return []
    
    # Method to implement the U in CRUD.
    def update(self, query, update_data):
        try:
            if query is not None and update_data is not None:
                result = self.collection.update_many(
                    query,
                    {"$set": update_data}
                )
                return result.modified_count
            else:
                return 0
        except Exception as e:
            print("An error occurred while updating data:", e)
            return 0

    # Method to implement the D in CRUD.
    def delete(self, query):
        try:
            if query is not None:
                result = self.collection.delete_many(query)
                return result.deleted_count
            else:
                return 0
        except Exception as e:
            print("An error occurred while deleting data:", e)
            return 0