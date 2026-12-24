"""
edit_view_single_project.py

Purpose:
    Provides a View / Edit Window on DelegateButton on HomeTableView
    This View enables the user to modify or view a project tasks

Depends on: 
    - utils.file_operations.FileManager

Exports: 
    EditSingleProjectView

"""
from PySide6.QtWidgets import (
    QApplication, QComboBox, QGraphicsDropShadowEffect, QMessageBox, QGroupBox ,QGridLayout, QScrollArea,
    QVBoxLayout, QWidget, QLabel, QHBoxLayout, QPushButton, QTextEdit, QLineEdit
    )

from PySide6.QtGui import QColor
from PySide6.QtCore import Signal

from app.utils.file_operations import FileManager
from app.views.tasks_view import TaskViewWidget
import logging

logger = logging.getLogger(__name__)

class EditSingleProjectView(QWidget): 
    """
    Setups the view for the editing or viewing a single project tasks

    Attributes:
        self.project_name (string) : the project name which is a sub-directory name in the directory PROJECTS
        self.project_data (dict) : empty dictionary which is used to store the project data 

    Example:
        >>> view = EditSingleProjectView("LizArt")
        >>> view.show()
    """
    closed = Signal() # used to send signal to the parent # used for styling the QStledButton | Other tasks
    # rerun = Signal()
    to_delete = Signal() # to_delete Signal is emitted when a project is deleted 
    def __init__(self, projectName):
        """

        """
        logger.info("Initiated EditSingleProjectView")

        super().__init__()
        self.project_name = projectName
        self.task_window = None
        logger.debug("project_name: %s", self.project_name)
        self.setWindowTitle(f"Edit Project: {self.project_name}")
        
        self.project_data = {}

        self.fileManagerIns = FileManager()
        self.project_data = self.fileManagerIns.read_single_project_data(project_name=self.project_name) # returns a project data in dictionary
        logger.debug("this is self.project_data:  %s", self.project_data)
        
        appLayout = QVBoxLayout() # main layout for the Widget window
        vLayout = QVBoxLayout() # vertical layout for the UI components holding project_details e.g Qlabel
        mywidget = QWidget() # widget to be added oto scrollArea
        myScrollArea = QScrollArea() # scrollableArea widget window
        myScrollArea.setWidgetResizable(True)
        buttonLayout = QHBoxLayout()

        saveBtn = QPushButton("save")
        manageBtn = QPushButton("Manage Tasks")
        exitBtn = QPushButton("exit")
        deleteBtn = QPushButton("Delete Project")

        manageBtn.clicked.connect(self.open_task_view)

        buttonLayout.addWidget(saveBtn)
        buttonLayout.addWidget(manageBtn)
        buttonLayout.addWidget(deleteBtn)
        buttonLayout.addWidget(exitBtn)

        def property_styled_label(text):
            """
            Used for styling QLabel component
            """
            labelStyled = QLabel(text)
            labelStyled.setStyleSheet('font-weight:400; font-size:15px; font-family: Verdana, Geneva, Tahoma, sans-serif; color: #3A3AC9;')
            return labelStyled
        
        def item_styled_label(text):
            labelStyled = QLabel(text)
            labelStyled.setStyleSheet('font-weight:200; font-size:20px; font-family: Verdana, Geneva, Tahoma, sans-serif; color: #2d3748;')
            return labelStyled

        if (len(self.project_data) == 0): 
            # set QWidget showing project  file is empty
            logger.debug("Could not find the project data for project: %s", self.project_name)
            return
        

        self.user_id = self.project_data["userId"]

        self.project_title_edit = QLineEdit()
        self.project_title_edit.setText(self.project_data["project_title"])

        self.project_owner_edit = QLineEdit()
        self.project_owner_edit.setText(self.project_data["project_owner"])
        
        self.project_tags_edit = QLineEdit()
        self.project_tags_edit.setText(self.project_data["project_tags"])

        self.project_description_edit = QTextEdit()
        self.project_description_edit.setText(self.project_data["project_description"])
        self.project_description_edit.setMinimumWidth(200)

        # self.project_status_edit = QLineEdit()
        # self.project_status_edit.setText(self.project_data["project_status"])

        self.status_combobox = QComboBox()
        # logger.debug("project_status: %s", self.project_data["project_status"])
        self.status_combobox.addItems(["Completed", "Upcoming", "On Hold", "In Progress", "In Planning"])
        if self.project_data["project_status"].lower() == "completed":
            self.status_combobox.setCurrentIndex(0)
        elif self.project_data["project_status"].lower() == "upcoming":
            self.status_combobox.setCurrentIndex(1)
        elif self.project_data["project_status"].lower() == "on hold":
            self.status_combobox.setCurrentIndex(2)
        elif self.project_data["project_status"].lower() == "in progress":
            self.status_combobox.setCurrentIndex(3)
        elif self.project_data["project_status"].lower() == "in planning":
            self.status_combobox.setCurrentIndex(4)
        else:
            self.status_combobox.addItem(f"Unknown project status: {self.project_data["project_status"]}")

        
        self.project_priority_edit = QLineEdit()
        self.project_priority_edit.setText(self.project_data["project_priority"])

        self.project_start_date_edit = QLineEdit()
        self.project_start_date_edit.setText(self.project_data["project_start_date"])

        self.project_start_time_edit = QLineEdit()
        self.project_start_time_edit.setText(self.project_data["project_start_time"])

        self.project_end_date_edit = QLineEdit()
        self.project_end_date_edit.setText(self.project_data["project_end_date"])

        self.project_end_time_edit = QLineEdit()
        self.project_end_time_edit.setText(self.project_data["project_end_time"])

        saveBtn.clicked.connect(self.save_project_info)
        exitBtn.clicked.connect(self.exit_view)
        deleteBtn.clicked.connect(self.delete_project)

        item_v_layout = QVBoxLayout()
        
        item_v_layout.addWidget(property_styled_label('Project Title'))
        item_v_layout.addWidget(self.project_title_edit)
        item_v_layout.addWidget(property_styled_label('Project Owner'))
        item_v_layout.addWidget(self.project_owner_edit)
        item_v_layout.addWidget(property_styled_label('Project Status'))
        item_v_layout.addWidget(self.status_combobox)
        item_v_layout.addWidget(property_styled_label('Project Tags'))
        item_v_layout.addWidget(self.project_tags_edit)
        item_v_layout.addWidget(property_styled_label('Project Priority'))
        item_v_layout.addWidget(self.project_priority_edit)
        item_v_layout.addWidget(property_styled_label('Project Description'))
        item_v_layout.addWidget(self.project_description_edit)
        item_v_layout.addWidget(property_styled_label('Project Start Date'))
        item_v_layout.addWidget(self.project_start_date_edit)
        item_v_layout.addWidget(property_styled_label('Project End Date'))
        item_v_layout.addWidget(self.project_end_date_edit)

        g_row_1 = QGroupBox(self.project_data['project_title'])
        item_v_layout.addLayout(buttonLayout)

        g_row_1.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 18px;
                border: 1px solid #3A3AC9;
                border-radius: 8px;
                padding: 10px;
                margin-top: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px;
                font-size:23px;
            }

            """)
        g_row_1.setLayout(item_v_layout)
        vLayout.addWidget(g_row_1)
        
        mywidget.setLayout(vLayout)
        myScrollArea.setWidget(mywidget)
        appLayout.addWidget(myScrollArea)
        self.setLayout(appLayout)
        self.setGeometry(200,200, 800,600)

    def closeEvent(self, event):
        """
        the closeEvent is a method handler that receives the Qt close event.

        """
        logger.debug("function to send Signal to parent")
        self.closed.emit()# emit the close event
        super().closeEvent(event) # this hides the Widget(QWidget) and closes is

    
    def save_project_info(self):
        """
        Method save_project_info is used for saving the project data.
        """
        logger.debug("this will save the project data")
        
        data = {
            "userId" : self.project_data["userId"],
            "project_id": self.project_data["project_id"],
            "project_title" : self.project_title_edit.text(),
            "project_owner" : self.project_owner_edit.text(),
            "project_tags" : self.project_tags_edit.text(),
            "project_description" : self.project_description_edit.toPlainText(),
            "project_status" :  self.status_combobox.currentText(),
            "project_priority" : self.project_priority_edit.text(),
            "project_start_date" : self.project_start_date_edit.text(),
            "project_start_time" : self.project_start_time_edit.text(),
            "project_end_date" : self.project_end_date_edit.text(),
            "project_end_time" : self.project_end_time_edit.text()
        }
        logger.debug("this is data in save_project_info: %s", data)

        operation_result = self.fileManagerIns.write_project_details(project_name=self.project_name, data=data)

        if operation_result: # true
            logger.debug("result true")
            QMessageBox.information(
                self, 
                "Save",
                "Project Details have been saved",
                buttons=QMessageBox.StandardButton.Ok 
            )
        else: 
            QMessageBox.critical(
                self, 
                "Status: Failed", 
                "Project Details have not been saved!",
                buttons=QMessageBox.StandardButton.Ok
            )

    def open_task_view(self):
        """
        The method open_task_view is used to open the TaskViewWidget window
        """
        logger.info("Opening add task view")
        if  self.task_window is None:
            self.task_window = TaskViewWidget(self.project_name, self.project_data.get("project_id"))
            self.task_window.closed.connect(self.on_task_view_closed)
            self.task_window.show()
        else:
            self.task_window.close()
            self.task_window = None



    def on_task_view_closed(self):
        """
        The method on_task_view_closed is connected to the TaskViewWidget closed signal
        """
        if self.task_window is not None:
            self.task_window.close()
            self.task_window = None


    def delete_project(self):
        result = QMessageBox.warning(
            self, 
            "Warning", 
            f"Are you sure you want to delete  project: {self.project_name}.\n This will delete the project and it's tasks. ",
            buttons = QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel
        )

        if result == QMessageBox.StandardButton.Ok:
            operation_result = self.fileManagerIns.delete_project(self.project_name)
            if operation_result:
                QMessageBox.information(
                    self, 
                    "Information", 
                    "Project has been deleted successfully"
                )

                self.to_delete.emit()
            else:
                QMessageBox.information(
                    self, 
                    "Information", 
                    "An error occured while deleting the project! Contact support"
                )


    def exit_view(self):
        """
        The method exit_view is used to close the view and connected to the exitBtn
        """
        print("close the view")
        self.close() # built in method for closing the Window


