"""
main.py


Purpose:
    The file main.py is the start of the application, where app  variable, instance of QApplication is set, followed by an instance of ConfigManager and SessionManager class and window variable for displaying the app window. 

Depends On:
    app.utils.session_manager.SessionManager
    app.utils.config_manager.ConfigManager
    app.views.home_view.HomeAppView
    app.views.form_window.MainFormWindow
"""
from PySide6.QtWidgets import QApplication
import sys
from app.utils.session_manager import SessionManager
from app.views.form_window import MainFormWindow
from  app.views.home_view import HomeAppView
from app.utils.config_manager import ConfigManager
import os
import logging
from rich.logging import RichHandler
logging.basicConfig(
    level=logging.DEBUG,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)],
)
logger = logging.getLogger(__name__)
logger.debug("")


def app_setup(app, config):
    """
    Method app_setup is used to setup theme , fonts for the application
    """
    theme = config.get("theme")


app = QApplication()
configManager = ConfigManager()
session_manager = SessionManager()
app_folder = configManager.config_dir

logger.debug("app_folder: %s", app_folder)
# IMPROVED LOGIC
if session_manager.session_is_valid():
    logger.debug("Valid session")
    user_info = configManager.get_user_details()
    window = HomeAppView(user_info["user_name"], user_info["user_id"])
else:
    logger.debug("No valid session found.")
    window = MainFormWindow(app, configManager.config_dir)


# OUTDATED LOGIC
# remember_me = configManager.get("remember_me")

# if remember_me is not None:
#     logger.debug("remember_me is not None")
#     if remember_me > 0:
#         logger.debug("user set remember_me")
#         # perform the comparison for session.
#         session_manager_inst = SessionManager()

#         if session_manager_inst.session_is_valid():
#             logger.debug("session is valid")
#             # if true user can skip login
#             user_info = configManager.get_user_details()
#             window = HomeAppView(user_info["user_name"], user_info["user_id"])
#         else:
#             logger.debug("session is not valid")
#             window = MainFormWindow(app, app_folder)
#     else:
#         logger.debug("remember_me is == 0")
#         window = MainFormWindow(app, app_folder)

# else:
#     logger.debug("remember_me is None")
#     window = MainFormWindow(app, app_folder)
# window = HomeAppView("alsongadizo@gmail.com", "f61cd257107a90b2cca3fcfc983da870")

window.show()

exit_code = app.exec()
sys.exit(exit_code)