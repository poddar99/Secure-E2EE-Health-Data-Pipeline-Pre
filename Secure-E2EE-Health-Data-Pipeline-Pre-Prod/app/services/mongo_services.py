from pymongo import MongoClient
from datetime import datetime , timezone , timedelta
from flask import jsonify

class MongoService:
    
    client_connection=None  #Class varaible to avoid repeated opeening of connections everytime data is sent by the pie
    def __init__(self,DB_URI):
        try:
            if(not MongoService.client_connection):
                MongoService.client_connection=MongoClient(DB_URI)
            self.db=MongoService.client_connection["medical_data_vault"]  # Access or Create this Database 
            self.collection=self.db["health_events"] #In the given database select this collection/table
        except Exception:
            raise ValueError("Error while Conecting to the DataBase")
    
    def format_date(self,data:dict)->None:
        """A method which converts the float timestamp value to actiual datetimestamp"""
        try:
            data["meta"]["event_date"] = datetime.fromtimestamp(data["meta"]["timestamp"], tz=timezone(timedelta(hours=5, minutes=30)))
            return data  #Now call the insert event to blind insert the data
        except Exception:
            raise KeyError("Key Error")
    
    
    def insert_health_record(self,data:dict)->str:
        try:
            insert_record=self.collection.insert_one(data)
            return str(insert_record.inserted_id)
        except DatabaseConnectionError:
            return jsonify({"status": "fail", "msg": "Persistence failed"}), 500
        
        
class DatabaseConnectionError(Exception):
    pass
        