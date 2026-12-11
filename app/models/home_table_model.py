"""
home_table_model.py

Purpose:
    Provides the TableModel used for HomeTableView in home_view.py
    The Model is used to drive the view(QTableView)

Exports: 
    HomeTableModel
"""

from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
import logging

logger = logging.getLogger(__name__)

class HomeTableModel(QAbstractTableModel):
    def __init__(self, project_data, headerData):
        super().__init__()
        self._data = project_data # assign data to myData: data will be passe to the class on creating object/instance
        self.headers = headerData
        self.project_keys = [
            'project_title',
            'project_priority',
            'project_start_date',
            'project_end_date',
            'project_status',
            'original_status',
        ]


    def rowCount(self, parent=QModelIndex()) -> int:
        # print(f"Number of rows of myData:  {len(self._data)}")
        return len(self._data)

    def columnCount(self, parent=QModelIndex()) -> int:
        # print(f"Number of column is {len(self._data[0])}") # row index 1  : basically length counts the number of items in an iterable: array we have 2 items: 2 columns
        if len(self._data[0]) == 0:
            # print(f"Returning 0")
            return 0
        else:
            return len(self.project_keys)
    
    # Unused method which was to be used to update the  data being passed to the HomeTableModel
    def removeRow(self, foundIndexes):
        if (len(foundIndexes) == 0 or len(foundIndexes) > self.rowCount()):
            return
        for index in foundIndexes:
            self.beginRemoveRows(QModelIndex(), index,index)

        self.endRemoveRows()


    def headerData(self, section, orientation, role=Qt.DisplayRole): # this methods returns a string for the header
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return str(self.headers[section])
            else:
                return str(section+1)
            

    def data(self, index, role=Qt.DisplayRole): # The `data` method must return the data as a string. We are doing `str(self._data[row][col])` which is correct.
        if not index.isValid():
            return None
        row = index.row()
        col = index.column()

        the_project = self._data[row]
        # logger.debug("the_project: %s", the_project)
        column_key = self.project_keys[col]
        # logger.debug("Column: %s, key: %s", col, column_key)

        if role == Qt.DisplayRole:
            return the_project.get(column_key, "")

        if role == Qt.ToolTipRole and self.project_keys[col] == "project_status":
            original_status = the_project.get("original_status", "Unknown")
            return f"Originally set as: {original_status}"



    def update_data(self, new_data):
        """
        Resets the model data to new_data

        - Args:
            new_data: new project data 
        """
        self.beginResetModel()
        self._data = new_data
        self.endResetModel()
        
