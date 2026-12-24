"""
projects_page_view.py

Purpose: this file is used to provide a QWidget to the user to fill  in a new project details

Depends: 
    - utils.file_operations.FileManager
    - views.tasks_view.TaskViewWidget
    - utils.file_operations.FileManager


Exports:
    ProjectViewAdd
"""

from PySide6.QtWidgets import QApplication, QComboBox, QPushButton, QLabel, QTextEdit, QFrame, QDateTimeEdit, QWidget, QVBoxLayout, QLineEdit, QHBoxLayout, QMessageBox
import sys, os, json
from PySide6.QtCore import QDate
from PySide6.QtCore import Signal
from typing  import cast
from datetime import datetime
import uuid

# import class
from app.views.tasks_view import TaskViewWidget
from app.utils.file_operations import FileManager

import logging

logger = logging.getLogger(__name__)
class ProjectAddView(QWidget):
    """
    Class ProjectAddView provides a QWidget Window used for adding a new project

    Attributes:
        - 

    Examples:
        >>> self.projectView = ProjectAddView()
        >>> self.projectView.show()
    """
    closed =  Signal()
    rerun = Signal()
    def __init__(self, userId):
        """
        Constructor method
        """
        
        super().__init__()
        self.user_id = userId
        self.fileManager = FileManager()

        self.setWindowTitle('Project Page')
        print(f"user_id : {self.user_id}")

        self.user_id = self.user_id.strip("@gmail.com")
        self.newDir = None
        self.task_window = None
        # page view
        appView = QHBoxLayout()

        # create 2 frames
        sideBarFrame = QFrame()
        projectFrame = QFrame()

        # setting the sidebar
        sideBarView = QVBoxLayout()
        # createTasks = QPushButton('Create Tasks')
        exitBtn = QPushButton("Exit")


        # createTasks.clicked.connect(self.open_project_tasks)
        exitBtn.clicked.connect(self.close_window)

        
        # sideBarView.addWidget(createTasks)
        sideBarView.addWidget(exitBtn)
        sideBarView.addStretch(0)



        # setting up mainProjectView === middle view 
        mainProjectView = QVBoxLayout()
        titleLabel = QLabel('Project Title')
        descriptionLabel = QLabel('Project Description')
        tagLabel = QLabel('Project Tags')
        priorityLabel = QLabel('Project Priority')
        statusLabel = QLabel('Project Status')
        startDateLabel = QLabel('Project Start Date')
        endDateLabel = QLabel('Project End Date')
        ownerLabel = QLabel('Project Owner')


        self.titleInput = QLineEdit()
        self.priorityInput = QLineEdit()
        self.projectTags = QLineEdit()
        self.status_combobox = QComboBox()
        self.status_combobox.addItems(["In Progress", "Completed", "On Hold", "Upcoming", "Cancelled"])
        self.ownerInput = QLineEdit()
        self.descriptionInput = QTextEdit()

        # adding functionality to LineEdits
        self.titleInput.setPlaceholderText("Enter Project Title: e.g FreeCodeCamp JS")
        self.ownerInput.setPlaceholderText("Enter Project Owner: E.g Your Name")
        self.priorityInput.setPlaceholderText("Enter value betwen 1 to 10")
        self.descriptionInput.setPlaceholderText("Enter Project Description")
        self.projectTags.setPlaceholderText("Enter project Tags: MERN, PySide6 GUI, Game Development")

        ## setting dates for start project time and end project time
        self.start_project_time_edit  = QDateTimeEdit()
        self.end_project_time_edit  = QDateTimeEdit()

        self.start_project_time_edit.setMinimumDate(QDate.currentDate())
        self.end_project_time_edit.setMinimumDate(QDate.currentDate().addDays(7))

        self.start_project_time_edit.setCalendarPopup(True)
        self.end_project_time_edit.setCalendarPopup(True)


        mainProjectView.addWidget(ownerLabel)
        mainProjectView.addWidget(self.ownerInput)
        mainProjectView.addWidget(titleLabel)
        mainProjectView.addWidget(self.titleInput)
        mainProjectView.addWidget(tagLabel)
        mainProjectView.addWidget(self.projectTags)
        mainProjectView.addWidget(descriptionLabel)
        mainProjectView.addWidget(self.descriptionInput)
        mainProjectView.addWidget(statusLabel)
        mainProjectView.addWidget(self.status_combobox)
        mainProjectView.addWidget(startDateLabel)
        mainProjectView.addWidget(self.start_project_time_edit)
        mainProjectView.addWidget(endDateLabel)
        mainProjectView.addWidget(self.end_project_time_edit)
        mainProjectView.addWidget(priorityLabel)
        mainProjectView.addWidget(self.priorityInput)


        saveBtn = QPushButton('Save')

        mainProjectView.addWidget(saveBtn)

        # adding functions to button
        saveBtn.clicked.connect(self.save_functionality)

        # adding layouts to frame
        sideBarFrame.setLayout(sideBarView)
        projectFrame.setLayout(mainProjectView)


        appView.addWidget(sideBarFrame)
        appView.addWidget(projectFrame)
        self.setGeometry(200, 0, 800,600)
        self.setLayout(appView)

    def close_window(self):
        print("Closing Window")
        self.close()


    # custom method to send closed signal to parent 
    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)


    # setting logic for the project Page
    def save_functionality(self):
        """
        The save_functionality method is used to save project details. It calls FileManager.write_project_details method
        """
        # get project details
        # after creating the project-title directory we need to get every lineEdit text: method: text()
        title_text  = self.titleInput.text()


        self.fileManager.create_project_folder(title_text)

        # getting project start and end date
        startDateTime = self.start_project_time_edit.dateTime()
        endDateTime = self.end_project_time_edit.dateTime()

   
        startDate = startDateTime.date().toString("yyyy-MM-dd")
        startTime = startDateTime.time().toString("hh-mm AP")

        endDate = endDateTime.date().toString('yyyy-MM-dd')
        endTime = endDateTime.time().toString('hh-mm AP')


        end_datetime_py = cast(datetime, endDateTime.toPython())
        logger.debug("Confirm on initial ending: %s", end_datetime_py.isoformat())
        # print("Without to String")
        # print(startDateTime.time())


        saving_message_response = QMessageBox().information(
            self,
            "Information",
            "Project Details will be Saved, Would you like to Proceed? ",
            buttons = QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
        )

        if saving_message_response == QMessageBox.StandardButton.Ok:
            logger.debug("Proceeding to save project data")

            id = uuid.uuid5(uuid.NAMESPACE_DNS, title_text).hex
            
            project_dictionary = {
                "userId": self.user_id,
                "project_id": id,
                "project_title": self.titleInput.text(),
                "project_owner": self.ownerInput.text(),
                "project_tags": self.projectTags.text(),
                "project_description": self.descriptionInput.toPlainText(),
                "project_status": self.status_combobox.currentText(),
                "project_priority": self.priorityInput.text(),
                "project_start_date":startDate,
                "project_start_time":startTime,
                "project_end_date":endDate,
                "project_end_time":endTime, 
                "initial_project_end_date_time":f"{end_datetime_py.isoformat()}"
            }
            logger.debug("new project dictionary: %s", project_dictionary)


            operation_status = self.fileManager.write_project_details(title_text, project_dictionary)
            if type(operation_status) is bool:
                if operation_status:
                    self.titleInput.clear()
                    self.priorityInput.clear()
                    self.projectTags.clear()
                    self.status_combobox.setCurrentIndex(0)
                    self.ownerInput.clear()
                    self.descriptionInput.clear()
                    QMessageBox.information(                                                  
                        self,                                                             
                        "Information",                                                    
                        "Project has been successfully created!",               
                        buttons=QMessageBox.StandardButton.Ok                             
                    )
                else:
                    QMessageBox.critical(                                                      
                        self,                                                                     
                        "Error",                                                                
                        "Project cannot be saved! Contact Maintainer",                                                               
                        buttons=QMessageBox.StandardButton.Ok                                     
                    )  
            elif type(operation_status) is dict:
                QMessageBox.warning(                                                    
                    self,                                                                     
                    "Warning",                                                                
                    "Your subscribtion will expire in 3 days. Please renew to avoid service interruption",                                                               
                    buttons=QMessageBox.StandardButton.Ok                                     
                )
        else:
            QMessageBox().warning(
                self,
                "Warning!",
                "Project Details will not be saved",
                QMessageBox.StandardButton.Ok
            )
    
    def open_project_tasks(self):
        # setting validation for the task window 
        if self.newDir is None or self.user_id is None:
            QMessageBox.critical(
                self,
                "Error",
                "No project directory or user ID specified."
            )
            return
     
        if self.task_window is None:
            title_text  = self.titleInput.text()

            self.task_window = TaskViewWidget(title_text)
            self.task_window.show()

    def emitRerunSignal(self, event):
        self.rerun.emit()
        super().closeEvent(event)







# app = QApplication()
# window = ProjectView("ffc75283e11d5314c5065a3d7da24748")
# window.show()
# exit_code = app.exec()
# sys.exit(exit_code)





"""

With to String
2025-07-14
Without to String
PySide6.QtCore.QDate(2025, 7, 14
"""