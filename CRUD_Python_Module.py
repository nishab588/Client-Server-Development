# MongoDB CRUD and aggregation module for the
# Grazioso Salvare Animal Rescue Dashboard.
#
# Provides reusable database operations and aggregation
# functionality for animal shelter data analysis.

from pymongo import MongoClient 

class AnimalShelter(object):
    """CRUD and aggregation operations for animal shelter records in MongoDB.""" 

    def __init__(self, username, password): 

        # Database connection settings.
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

    # Method to implement the C in CRUD.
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

    # Method to execute MongoDB aggregation pipelines for data analysis.
    def aggregate(self, pipeline):
        try:
            if not isinstance(pipeline, list):
                raise ValueError("Aggregation pipeline must be a list.")

            result = self.collection.aggregate(pipeline)
            return list(result)

        except Exception as e:
            print("An error occurred while executing aggregation:", e)
            raise
    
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