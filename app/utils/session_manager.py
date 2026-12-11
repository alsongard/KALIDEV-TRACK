"""
session_manager.py

Purpose:
    Provides class SessionManager used for checking sessions

Depends On:

"""

from pathlib import Path
import json
import logging
from datetime import datetime


logger = logging.getLogger(__name__)

class SessionManager() : 
    """
    """
    _instance = None
    
    def __new__(cls): # overwritting the __new__ method which is called first when an object is set in the memory
        """
        Override __new__ method
        
        Args:
            cls: this represent the class itself
        """
        if cls._instance is  None:
            # assign instance the class itself
            cls._instance = super(SessionManager, cls).__new__(cls)
            # call _init_config
            cls._instance._init_config()
        return cls._instance


    def _init_config(self):
        """
        Initialize SessionManager Object
        """

        self.config_dir =  Path.home()/ ".config/devtrack" 
        self.session_file_path = self.config_dir / "session.json"

        self.session_data = {
            "previous_remember_me": 0,
            "start_time" : 0.0,
            "expiry_time": 0.0
        }

        if not self.session_file_path.exists(): #using  same to if condition is False: 
            self.create_session_file()


    def create_session_file(self):
        """
        Method create_session_file is used to create a session.json file
        """
        if not self.session_file_path.exists():
            with open(self.session_file_path, "w") as file:
                json.dump(self.session_data, file)


    def read_session_file(self) -> dict:
        """
        Method read_session_file is used to read the session.json file and return  dictionary
        """
        if not self.session_file_path.exists():
            self.create_session_file()

        with open(self.session_file_path, "r") as file:
            self.session_data = json.load(file)

        return self.session_data


    def session_is_valid(self):
        """
        Method session_is_valid returns Boolean which shows whether user session is still valid (remember me after how many days)
        """
        if self.session_file_path.exists():
            with open(self.session_file_path, "r") as file:
                self.session_data = json.load(file) 
        else:
            self.create_session_file()

        today = datetime.now()
        today_timestamp = today.timestamp()

        if (self.session_data["expiry_time"] >= today_timestamp): # expiry_date is in future, greater, means session["expiry_date"] is valid
            return True
        elif (self.session_data["expiry_time"] < today_timestamp): # else it's False (expired)
            return False 

    def save_session_data(self, days):
        """
        Method save_session_data is used to save/update the session info if remember_me changes

        Args: 
            days(int) : the new number of days the user session should be valid 
        """
        
        new_expiry = datetime.now().timestamp() + (float(days) * 24 * 60 * 60)
        self.session_data["previous_remember_me"] = days
        self.session_data["expiry_time"] = new_expiry

        with open(self.session_file_path, "w") as file:
            json.dump(self.session_data, file)
            logger.debug("Data has been successfully added")


    def clear_session(self) -> bool:
        """
        Method clear_session is used to clear the session settings of the user
        """
        session_info = {
            "previous_remember_me": 0,
            "start_time" : 0.0,
            "expiry_time": 0.0
        }
       
        with open(self.session_file_path, "w") as file:
            json.dump(session_info, file)

        self.session_data = session_info
        return True