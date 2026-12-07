"""
configManager.py

Purpose: 
    file configManager.py is used for setting a single instance of ConfigManager
Depends on:
    app.utils.session_manager.SessionManager

"""
from datetime import datetime
from pathlib import Path
import logging
import os
import traceback
import sys
from json import load, dump

from app.utils.session_manager import SessionManager


logger = logging.getLogger(__name__)

class ConfigManager():
    _instance = None

    def __new__(cls): # overwritting the __new__ method which is called first when an object is initialized
        """
        Override __new__ method
        
        Args:
            cls: this represent the class itself
        """
        if cls._instance is None:
            # assign instance the class itself
            cls._instance = super(ConfigManager, cls).__new__(cls)
            # call __init__config
            cls._instance._init_config()
        return cls._instance


    def _init_config(self):
        """
        Method _init_config is use to set the path for file: settings.json
        Then sets self.settings_data with default values used for the application
        and calls the method load()
        """
        # Setup the app directory path  
        if getattr(sys, 'frozen', False):
            # Running  in a Pyinstaller bundle
            self.app_dir = Path(sys._MEIPASS) # temporary folder used in pyinstaller
            logger.debug("Running in Pyinstaller bundle")
        else:
            # Running in normal Python environment
            logger.debug("Running in normal python environment")
            self.app_dir = Path(__file__).resolve().parent.parent.parent

        logger.debug("app_dir: %s", self.app_dir)
        
        # Setup the config directory for settings & user json file
        self.home_direcory = Path.home()
        self.config_dir = self.home_direcory/ ".config/devtrack"
        if self.config_dir.exists() is False:
            os.mkdir(self.config_dir)
            logger.debug("Creating devtrack directory: %s", self.config_dir)

        # set filename for settings.json
        self.settings_path =  self.config_dir /"setting.json" # or f"{self.app_dir}/settings.json" but this would change logic
        logger.debug("setting filepath: %s", self.settings_path)

        self.settings_data = {
            "theme": "True",
            "font_family" : "Arial", 
            "email_for_notification": "False",
            "save_before_exiting": "True",
            "maximize_window_on_open": "False",
            "mongodb_url": "",
            "model_name": "", 
            "remember_me": 0
        }

        # call load() method
        self.load()


    def create_settings_file(self):
        """
        Method create_settings_file is used to create a settings.json file if it does not exist
        """
        # if self.app_dir.exists():
            # create file name settings.json
        if self.settings_path.exists() is False:

            with open(self.settings_path, 'w') as file:
                dump(self.settings_data, file)
    
    def load(self):
        """
        # Method load is used to read the settings of the application in settings.json and load them to self.settings_data dictionary
        """
        logger.debug("Method load executed")

        if self.settings_path.exists():
            try:
                # read file
                logger.debug("Reading settings.json file")
                
                with open(self.settings_path, 'r') as file:
                    data = load(file)
                    logger.debug("data from settings: %s", data)
                    self.settings_data.update(data)
                
            except Exception as err:
                # log error
                logger.debug("Error while reading settings.json file: %s", err)
        
        else: 
            logger.debug("file settings.json does not exist. path: %s", self.settings_path)
            self.create_settings_file()
            


    def save(self) -> bool:
        """
        Method save is used to save settings info and write data to settings.json file
        """
        logger.debug("Method save executed")
        if self.settings_path.exists(): 
            try:
                with open(self.settings_path, 'w') as file:
                    dump(self.settings_data, file)
                logger.debug("Data saved successfully")


                session_manager = SessionManager()
                if session_manager.session_data["start_time"] == 0.0:
                    # get now_timestamp for setting the first time the session will be recorded
                    now_timestamp = datetime.now().timestamp()
                    session_manager.session_data["start_time"] = now_timestamp

                # get remember_me for setting expiry
                if session_manager.session_data["previous_remember_me"] != self.settings_data["remember_me"]: # not equal means they have changed, on installation to ensure proper logic, the app sets remember_me values to 0
                    remember_me_val = self.settings_data["remember_me"] # new remember value
                    session_manager.session_data["start_time"] = datetime.now().timestamp() # updates the start_time since remember me has changed
                    session_manager.save_session_data(remember_me_val)
                return True
            except Exception as err:
                full_error_details = traceback.format_exc()
                logger.debug("Failed saving data: %s", full_error_details)
                return False

        logger.debug("Error: %s does not exist", self.settings_path)
        return False # file does not exist


    def get(self, key): 
        """
        Method get is used to return a value from the self.settings_data dictionary

        - Args:
            key (string) : a key in self.settings_data dictionary
        """
        if self.settings_data[key] is not None:
            return self.settings_data[key]


    def set(self, key, val) -> bool:
        """
        Method set is used ot set a value for a key in self.settings_data dictionary

        - Args:
            key (string) : a key in self.settings_data dictionary
            val (string) : a value in self.settings_data dictionary

        Return:
            True: Operation Success
            False: Operation False
        """
        if self.settings_data[key] is not None:
            self.settings_data[key] = val
            return True # operation success
        else:
            return False # operation not success

    def get_user_details(self) -> dict:
        """
        Method get_user_details is used to retrieve the user details(username and uuid)
        """
        user_file = self.config_dir/ "user.json"
        with open(user_file, "r") as file:
            user_data = load(file)

        if user_data["user_name"] and user_data["user_id"]:
            return {
                "user_name": user_data["user_name"], 
                "user_id":user_data["user_id"]
            }

        else:
            return {
                "user_name": "uknown", 
                "user_id": 00
            }