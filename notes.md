## Manipulating data in QTableView
From the docs this involves 2 functions : flags, setData in the model
Remember that the model drives the data to the View .

- setup the flag() method in your method
```py
def flags(self, index):
    return (
        Qt.ItemFlag.ItemIsSelectable 
        | Qt.ItemFlag.ItemIsEnabled
        | Qt.ItemFlag.ItemIsEditable
    )

```




-  the next method is using setData(). 
This method is the model's interface between Qt and your data object. It takes care of making the changes to the data.

```py
def setData(self, index, value, role ):
    if role == Qt.ItemDataRole.EditRole:
        self._data[index.row()][index.column()] = value
        return True
```

However , using the above method will result in   the entire current cell data being erased. To enable editing of a cell, with it's information you will need to return it's current value and the updated value. Without this every time you select a Table Cell, the cells becomes empty

```py
def setData(self, index, value, role ):
    if role == Qt.ItemDataRole.EditRole:
        current_value = self._data[index.row()][index.column()]
        self._data[index.row()][index.column()] = current_value +  value
        return True
```


## Working with QStyledItemDelegate
The class above is used to add widgets to a TableView. It sits in between/middle of the Model and the  View. 

To use QStyledItemDelegate you subclass a class , which provides the below methods:
- ``paint(QPainter *painter, const QStyleOptionViewItem &option, const QModelIndex &index) ``
this is where you draw the custom content for the item. 

- ``createEditor(QWidget *parent, const QStyleOptionViewItem &option, const QModelIndex &index)``
the createEditor method enables the creationg of the custom widget (Like a QSpinBox or QComboBox) used for editing an item

- ``setEditorData(QWidget *editor, const QModelIndex &index)``
The setEditorData method transfers data from the model to your custom widget
 

- ``setModelData(QWidget *editor, QAbstractItemModel *model, const QModelIndex &index)``
This transfers data from your custom editor widget back to the model

- ``updateEditorGeometry(QWidget *editor, const QStyleOptionViewItem &option, const QModelIndex &index)``
This positions and sizes the editor widget correctly.


Further information from docs:
QStyledItemDelegate is the default delegate that is used by all QItem Views e.g QTableView

``displayText (value, local)`` This function returns the string that the delegate will use to display the Qt::DisplayRole of the model in locale. value is the value of the Qt::DisplayRole provided by the model.

does this method state that it sets the text for a button.

Also i have some further questions:
- why not use QPushButton and use QStyleOptionButton. What is the difference


## QWidget
What is a QWidget:this is an empty GUI widget
```py
window = QWidget()
window.show()
```

**How to use try except else finally block**

We use the try block to run code , if an error occurs this error is handled gracefully by the catch block
The else block runs the code when either try or catch block is executed
The finally block will always run if either the try or catch block is executed
```py
try:
    print(x)
except: 
    print("Error: X is undefined")
else:
    print("Status: ")
finally:
    return 0 # return 1
```


QMessageBox built in Interfaces/Methods for displaying messages:
```py
QMessageBox.warning(
	self,
	"Warning", 
	"Your subscribtion will expire in 3 days. Please renew to avoid service interruption"
	buttons=QMessageBox.StandardButton.Ok
)


QMessageBox.information(
        self,
        "Information",
        "Your tax return has been successfully submitted.",
        buttons=QMessageBox.StandardButton.Ok
)
QMessageBox.critical(
        self,
        "Error",
        "Failed to connect to the server. Please check your internet connection and try again.",
        buttons=QMessageBox.StandardButton.Ok
)
QMessageBox.question(
        self,
        "Confirm Action",
        "Are you sure you want to delete this file? This action cannot be undone.",
        buttons=QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        defaultButton=QMessageBox.StandardButton.No
)

```

The return value of QMessageBox is a ``QMessage.StandardButton``. In the example below, one can check the return value to perform other operations.

```py

result = QMessageBox.question(
    self,
    "Confirm Action",
    "Are you sure you want to delete this file? This action cannot be undone.",
    buttons=QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
    defaultButton=QMessageBox.StandardButton.No
)

if result:
    # perform operation

```

**Error : Positional argument error**  
Positional argument: not parameter name is used when passing the argument
Keyword argument: key=argument

Python requires that all positional argument come before keyword argument
```py
def sum(a, b, c):
	return a + b + c

print(sum(a=2, 4, c=8)) # results in the error: Positional argument error

print(sum(2, 4, c=8)) # this works
```


## Signals
To pass a signal from your child window widget to parent we use the Signal() class
```py
class ChildWindow(QWidget):
    closed = Signal()


    def __init__(self):
        super().__init__()
        exitBtn = QPushButton("Exit")
        exitBtn.clicked.connect(self.close_window)

    # custom method 
    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)

    def close_window(self):
        self.close() # this method is used for closing the window

class ParentWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.childW = None

        openChildBtn = QPushButton("Open Child")

    
    def to_open_child_window(self):
        if self.childW is None:
            self.childW = ChildWindow()
            self.childW.closed.connect(self.on_child_window_run)
            self.childW.show()
        else:
            if self.childW is not None:
                self.childW.close()
                self.childW = None

    def on_child_window_run(self):
        self.childW = None
```
- ``self.close()`` this is a built in method inherited from QWidget (and its ancestor QObject). When you call it:
- Qt generates a close event
- The event is delivered to the widgets closeEvent() handler. *the custom method ``closeEvent(self,event)``*
- if ``closeEvent()`` method accepts the event, which is the same as ``super().closeEvent(self, event)`` the widget is hidden and closes.


```
User clicks "Exit" in child
        │
        ▼
exitBtn.clicked → self.close_window() → self.close()
        │
        ▼
Qt creates a QCloseEvent and calls ChildWindow.closeEvent(event)
        │
        ├── self.closed.emit() ────► Parent.on_child_window_run()
        │                                 └── self.childW = None
        │
        └── super().closeEvent(event) → QWidget hides the window
```


## Logging
To setup logger, we do the following:
```py
import logging

# settup the logger
logging.basicConfig(
    level=logging.DEBUG, # the level of logger e.g DEBUG, INFO
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True)],
    datefmt="[%x]"
)

logger = logging.getLogger(__name__)

logger.debug("info is correct")
```


## Refreshing QTableView using QAbstractTableModel 

QAbstractTableModel refresh after data change beginResetModel endResetModel

To notify  any view such as (QTableView or QListView) whose data is passed through the a model of changes on data, we use the function ``endResetModel()``. 
it's part of a pair with the ``beginResetModel()`` method.  Both methods must be called within the table Model.
Example:
```py
def udpateDate(const QModelIndex& index, const QVariant^ value, newData) {
    beginResetModel()
    self._data = newData
    endResetModel()
}
```

While the above method works, it is expensive. Only use it incases you are entering a new csv file e.t.c


In a small case, where you're removing rows use the below:
```py
removeRow(int row) {
    if (row < 0 || row >= rowCount(QModelIndex())) {
        return;
    }

    beginRemoveRows(QModelIndex(), row, row);

    // ... remove the item from your internal data structure ...

    endRemoveRows();
}
```

**Using Comprehension**
```py
self._display_projects = [
	{k: v for k,v in p.items() if k in keys}
	for p in self._all_projects
	if p.get("project_status").lower() == "completed" or p.get("project_status").lower() == "finished"
]
```



## Using DocStrings for file module, class and function 
Examples:

- **DocStrings for File Modules**
```py
"""
home_view.py

Purpose:
    Provides the main landing view for KALIDEV-TRACK.
    Displays a table of projects and the action buttons for managing them.

Depends on:
    - models/home_table_model.HomeTableModel
    - views/project_page.ProjectViewAdd
    - utils.file_operations.load_projects

Exports:
    HomeView
"""
```

- **DocStrings for Class**
```py
class TableModel(QAbstractTableModel):
    """
    Read-only table model that maps a 2D list to a QTableView.

    Attributes:
        _data (list[list]): Row-major data, e.g. [["A", 1], ["B", 2]]
        _headers (list[str]): Column header labels.

    Example:
        >>> model = TableModel([["A", 1]], ["Name", "Count"])
        >>> model.rowCount()
        1
    """
```

- **DocStrings for functions**
```py
def load_projects(project_dir: str) -> list[dict]:
    """
    Read all project JSON files from the given directory.

    Args:
        project_dir (str): Absolute path to the PROJECTS folder.

    Returns:
        list[dict]: Each dict has keys:
            - project_name (str)
            - status       (str)
            - phases       (list[dict])

    Raises:
        FileNotFoundError: If project_dir does not exist.

    Example:
        >>> load_projects("/home/user/PROJECTS")
        [{'project_name': 'my-app', 'status': 'Active', ...}]
    """
```




# UI Components
The below shows some of the most common Widgets:
- QLineEdit
QLineEdit is used to get user input 

**Common methods**
- setText(): this sets the text for the QLineEdit
- clear(): this clear the text  in the QLineEdit
- text() : get's the text (retrieves the text from the user)





## TOML 
Tom Obvious Minimal Language

**Why use TOML**
- TOML in Python refers to a minimal configuration file format that’s convenient to read and parse.
- TOML files are primarily used for configuration, separating code from settings for flexibility.
pyproject.toml is crucial for package configuration and specifies the build system and dependencies.
- Loading a TOML file in Python involves using tomli or tomllib to parse it into a dictionary, with tomlib being the standard in pythob


## Which Packages to Add to Dependency or build
using the command below:

1. Install the package: 
```bash
pip install pipdeptree

pipdeptree
# the output of this command is a tree of packages

# e.g
Send2Trash==2.1.0
watchfiles==1.2.0
┗━━ ✓ anyio required: >=3.0.0 installed: 4.14.2
    ┗━━ ✓ idna required: >=2.8 installed: 3.19
```
Add packages that are not tested, from which you could determine if it's a dependency or not


2. Using the command:
```bash
pip show <package_name>
```


## Dynamic Widgets On User Action
To add widgets to a layout after a user clicks a button or performs somethings , we can use the following concept/example below.
```py
class AddingWidgets(QWidget):
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout(self)
        self.address_count = 1
        self.input_array = []
        self.label_array = []

        # GroupBox for holding UI Components
        self.groupBox = QGroupBox()

        # layout for the groupBox
        self.vert_layout = QVBoxLayout() 

        label = QLabel(f"Address {self.address_count}: ")
        address_input = QLineEdit()
        self.input_array.append(address_input)
        self.label_array.append(label)
        self.vert_layout.addWidget(label)
        self.vert_layout.addWidget(address_input)
        self.groupBox.setLayout(self.vert_layout)

        self.main_layout.addWidget(self.groupBox)

        # button layout
        button_layout = QHBoxLayout()
        self.add_address = QPushButton("Add Address")
        self.add_address.clicked.connect(self.adding_new_widget)
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.save_address_info)
        button_layout.addWidget(self.add_address)
        button_layout.addWidget(self.save_btn)

        self.main_layout.addLayout(button_layout)

        

    def adding_new_widget(self):
        self.address_count+=1 
        label = QLabel(f"Address {self.address_count}")
        address_input = QLineEdit()
        self.vert_layout.addWidget(label)
        self.vert_layout.addWidget(address_input)

        self.label_array.append(label)
        self.input_array.append(address_input)

    

    def save_address_info(self):
        for index, input_component in enumerate(self.input_array):
            print(f"Index: {index}\t {input_component.text()}")

```


## Working with QComboBox
The QComboBox provides options for selecting text. 
The QComboBox provides the below signals which can be connected to slots(methods):

**Example**
```py
combobox = QComboBox()
combobox.addItems(["One", "Two", "Three"])
```

**Signals**  
- currentIndexChanged Signal  
the currentIndexChanged signal provides the new index for the selected item
```py
combobox.currentIndexChanged.connect(self.index_changed) # the currentIndexChanged is a signal that is emited when the index value of QComboBox changes
def index_changed(self, index):
    print(index)
```
- currentTextChanged  
the currentTextChanged Signal provides the text of the new selected item
```py 
combobox.currentTextChanged.connect(self.text_changed) # signal is emited when the text changes in QComboBox
def text_changed(self, text):
    print(f"text changed: {text}")
```

**Methods** 
- currentText is used to retrieve the current text the QComboBox has been seen selected

```py
module_status_selector = QComboBox()
module_status_selector.addItems(["Pending", "Completed", "In Progress"])

def save(self):
    module_status_selector.currentText()
```


## Removing an item from a layout
To remove a widget from a layout we use the ``removeWidget()`` followed by ``deleteLater()`` method


**Strings**  
python empty strings are treated as falsy (False)

```py
>>> if s:
...     print(f"s is not empty: {s}")
... else:
...     print("s is empty")
... 
s is empty
```

## Using partial method for remembering arguments
In a case whereby create a button or an Widget in a loop, and the given widget has a signal that is emmited on click e.g QPushButton, we use the ``partial()`` method to give it the argument to be used by the slot(a function)

E.g
```py
for item in self.all_data:
    titleBtn = QPushButton(item["title"])
    titleBtn.clicked.connect(partial(self.open_title_view, item["title"]))
```

## Using lambda for setting arguments for QPushButton
In cases where you which the slot function of a Signal to remember an argument passed to it, one can use ``labmda``
as shown below:

```py

backupBtn = QPushButton("backup")
backupBtn.clicked.connect(
    lambda  checked, title=item["project_title"]: self.backup(title, checked)
)

# your predefined method
def backup(self, title, checked):
    # perform something
```

The above can be usefull in cases whereby the checked boolean value is required. 


## Version of clicked signal in Pyside6
Pyside6 has 2 version of clicked:

- ``clicked()`` : Zero argument clicked singal. that takes no arguemnt
- ``clicked(checked: Bool)`` : Default checked argument

## Accessing Widgets in QGroupBox
Example:
```py

self.group_box = QGroupBox()
self.radio1 = QRadioButton("Option 1")
self.radio2 = QRadioButton("Option 2")

group_box_layout = QVBoxLayout()
# add widgets to layout
self.group_box.setLayout(group_box_layout)


# the below accesses all QLabel widgets in the GroupBox
self.group_box.findChildren(QLabel)

# A single widget by type + objectName
btn = self.group_box.findChild(QPushButton, "my_button")
```

To retrieve the title of a QGroupBox:
```py
# Read the current title
current = self.group_box.title()  # "Subtask 
```

## Adding & Removing Rows from a Table
1. Adding/Inserting rows
To insert rows, one must override the ``insertRows()`` method of QAbstractTableModel
```py
def insertRows(self, position, rows, parent=QtCore.QModelIndex()):
    self.beginInsertRows(parent, position, position + rows -1)
    for i in range(rows):
        default_row = [""] * self.columnCount(None) # creates a list with empty values
        self._data.insert(position, default_row) # inserts the row  at the given position
    self.endInsertRows()
    return True
```

- ``beginInsertRows()`` : this method informs the views that rows are bout to be added
- actual modify the data using
- ``endInsertRows()`` : the method notifies the view that the insertion operation has ended
- ``position`` is the insertion point and ``rows`` is the number of rows to insert.


2. Removing rows
to remove rows from a Table we override: ``removeRows()`` method
```py
def removeRows(self, position, rows, parent=QtCore.QModelIndex()):
    self.beginRemoveRows(parent, position, position + rows - 1)
    
    for i in range(rows):
        del self._data[position]
    self.endRemoveRows()
    return True
```

## Passing widget to a layout's parent
Instead of having to set the layout for a Widget, you could pass a Widget to the layout.
E.g
```py
account_gb = QGroupBox("Account")
account_gb_layout = QVBoxLayout(account_gb)
```


## Images in PySide6
In PySide6, to set an image we use ``QImage`` which is used to hold the image data and ``QLabel``
for displaying the image.

```py
image= QPixmap("Image_location")
image_label = QLabel()
image_label.setPixmap(image)
```


## Menu Bar
- Defining you QAction
```py
open_file_action = QAction("&Open file")
open_file_action.setStatusTip("Opens windw explorer")
open_file_action.triggered.connect(self.open_file_manager_application)



def open_file_manager_application(self):
    """
    """
    logger.debug("Opens up file manager application")
```

```py
self.menu = self.meuBar()


file_menu = menu.addMenu("&File")
file_menu.addAction(open_file_action)
```

Method ``self.menuBar()`` must be called on a class that inherits from the  QMainWindow class. 

You can define a single QAction, defining the triggered action, and then add this action to both the menu and the toolbar. Each QAction has names, status messages, icons, and signals that you can connect to (and much more).


## Pyside6 Packaging & Deployment
Packaging enables users to run the executable application without necessarily having to install python or pyside6. *In PySide6 applications, packaging refers to the process of converting your Python code and all its dependencies into a standalone executable that can run on end-user systems without requiring Python or PySide6 to be installed.*


**Qt Resource System (QRC)**  
The qt resource system provides an platform-independent way to store binary files in the application executable. What this achieves(useful for):

- Embedding images, icons, QSS stylesheets, and other assets directly in your executable
- Simplifying deployment by eliminating the need to distribute resource files separately
- Ensuring resources are always available to your application, regardless of installation location

**QRC File Structure**
A QRC file is an XML file that matps file paths to resource identifiers. These file have a .qrc extension .

```xml
<!DOCTYPE RCC>
<RCC version="1.0">
    <qresource prefix="/icons">
        <file>Resources/Icons/app_icon.png</file>
    </qresource>
    <qresource prefix="/styles">
        <file>Resources/Styles/dark_theme.qss</file>
    </qresource>
</RCC>
```
The above file should list all the resources that the application requires.

**Compiling QRC to Python**  
to compile qrc files, we use ``pysdie6-rcc`` 
```bash
pyside6-rccc resource.qrc -o resource_rc.py
```

Then one can use this resources in their application as follows:
```py
import resource_rc

app_icon = QIcon(":/icons/app_icon.png")
```

**Tools for packaging Pyside6 Desktop Applications**

| Tool | Advantage | Considerations | 
| ---- | ---- | ---- |
| PyInstaller |	Most widely used, handles Qt dependencies well |	Larger package size |
| cx_Freeze |	Good for cross-platform applications	| Requires more configuration for Qt apps |
| Nuitka |	Creates compiled C executables, potential performance benefits |	More complex setup |

- Pyside6 application source code
- Resource Compilation
- Packaging Tool (Pyisntaller/cx_Freeze/Nuitka)
- StandAlone Executable
- Distribution Package 

To  package the application, one can use:
```bash
pyinstaller --name=AppName --windowed --icon=app_icon.ico main.py
```

**Handling Errors when building your application**
In some cases you might notices that building your application using ``pyinstaller file.spec | file.py``  results in an error e.g Module not  found, in this case do the below:

```bash
# uninstall the Pyside6 and it's other dependencies

pip uninstall pyside6 pyside6_essentials pyside6_addons shiboken6 -y

# Nuclear option — remove leftover files manually
rm -rf $(python3 -c "import site; print(site.getsitepackages()[0])")/PySide6
rm -rf $(python3 -c "import site; print(site.getsitepackages()[0])")/shiboken6
python3 -m pip install PySide6   

# then you can package your application 

python3 -m PyInstaller --clean --noconfirm main.py  
python3 -m PyInstaller --clean --noconfirm main.spec
```
the flag --clean is used to ensure that pyinstaller does not use any previous built cache 
the --noconfirm is used to skip the user interactive, e.g when dist directory exist 

after packaging your application you might want to test if it is working: change directory (cd) to dist directory and then run the executable file e.g ``./main``

**Setting the data source and package name**  
You might notice that though the application can be run, some images might be missing. To fix this set the data key in ``file.spec`` to have the below:
```py
data=[('source directory', 'destination directory')] 

# e.g
datas=[('app/resources', 'app/resources')],
```
To set a different name for the application, you must set the name in ``EXE`` and ``CONTROL`` properties
e.g 
```py
name='DevTrack'
```



# Building Debian package
To build a debian package for the application, we need the following:
A parent directory e.g ``kalidev-package``
```
# Directory Structure

kalidev-package/
├── DEBIAN/
│   └── control
└── usr/
    ├── bin/
    │   └── kalidev-track (A bash script that runs the app)
    ├── lib/
    │   └── kalidev-track/ (Put the contents of dist/KALIDEV-TRACK/ here)
    └── share/
        ├── applications/
        │   └── kalidev-track.desktop
        └── icons/
            └── kalidev-track.png
```

- **DEBIAN directory**: contains the control file which has metadata information
e.g 
```
Package: kalidev-track
Version: 1.0.0
Architecture: amd64
Maintainer: Gard Alson <alsongadizo@gmail.com>
Description: A project and task tracker for developers.
```

- **usr directory**: contains the below directories
    - **usr/lib** : contains the application files e.g ``devtrack _internal``
    - **usr/bin** : contains the script file pointing to the application to be run e.g ``/usr/lib/devtrack`` in our case
    - **usr/share/application** : contains the file.desktop file which contains the below:
        ```
        [Desktop Entry]
        Name=DevTrack
        Exec=kalidev-track
        Icon=kalidev-track
        Type=Application
        Categories=Development;
        ```
     - **usr/share/icons** : contains the application icon


# Buildign Arch Package
To build the packaging for the application for Arch OS, we can use either of the following options.

**OPTION A:** Using the ready-made debian package  
    
1. Create a bash script file: PKGBUILD (name it exactly) 

    ```bash
    # Maintainer: Your name

    pkgname='Name of the package'
    _pkgname='Name of the package'
    pkgver='1.0' # version for the application , can match the release tag
    pkgrel=1 # release main version
    epoch=
    pkgdesc='Short description of your application <= 80 characters'
    arch=('platform') # e.g x86_64
    url='https:://github.com/username/repository_name'
    license=('the license for your application') # GPL-2.0-only
    depends=('the depencies your application required' ) # e.g  'glibc' 'gcc-libs'
    optdepends=('What extra modules your appication depends on') # e.g 'ollama: local AI assistant' NB: in the given format: Module: Description 
        
    provides=("${_pkgname}")
    conflicts=("${_pkgname}")

    source=("${pkgname}-${pkgver}.deb::https://github.com/username/reponsitor-name/releases/download/v${pkgver}/file_name.deb")
    sha256sums=('a sha256sum  for the downloaded file')

    package() {
        cd "${srcdir}"

        # A .dev is an ar archive: unpack it to get control.tar.* and data.tar.*
        bsdtar -xf "${pkgname}-${pkgver}.deb"

        # The payload (usr/bin, usr/lib, usr/share) lives in data.tar.*
        bsdtar -xf data.tar.* -C "${pkgdir}"
        chown -R root:root "${pkgdir}" # fixed Error on ``nampac file.pkg.tar.zst`` owned by user:user
    }

    ```
<br>
<br>


```
pkgname='devtrack-bin'
_pkgname=kalidev-track
```

| Name | What it is | Where it appears |
| --- | ---- | ---- |
| devtrack-bin | Pacman package name |pacman -S  devtrack-bin, pacman -Q
| kalidev-track |	Installed executable |	terminal command, .desktop Exec=
| KALIDEV-TRACK	| Project/release name	GitHub, window title


```
provides=("${_pkgname}")
conflicts=("${_pkgname}")
```
2. Use command ``mkpkbuild -si`` or if you named it to another file(not recommended) use flag: ``-p filename``  

    ```bash
    makepkgbuild -si 
    ```

    Flag Descriptions:
    -s : Automatically install missing build/runtime dependencies via ``pacman -S``
    -i : After a successfully build, install the resulting *.pkg.tar.zst via ``pacman -U``

    in short: ``-si``: get dependencies, build and then install . 
    -p: When using another filename
    -g: download sources and print hashed to stdout

**OPTION B:** Building from Pyinstaller & Packaging it. 


# Prop Drilling
in cass whereby, a config or a variable is required by another module, instead of passing this variable from one class to another, we use a class, which  only one instance can be found in the application.
Some of this variables are called global application state (like ocnfiguration and paths)

Example:
```py
class ConfigManager():
    _instance = None

    def __new__(cls): # overwritting the __new__ method which is called first when an object is initialized
        """
        Override __new__ method
        
        Args:
            cls: this represent the class itself
        """
        if cls._instance is None:
            # assign instance the class itselft
            cls._instance = super(ConfigManager, cls).__new__(cls)
            # call __init__config
            cls._instance._init_config()


        return cls._instance

```

**Explanation of the above code:**  

- Class Variables
class variables are variables belong to a class and can be accessed from a class
```py
class Student:
    schoolName = "Playway"
    def __init__(self, name, age):
        self.name = name
        self.age = age
    def get_marks():
        self.english = 80
        self.maths = 90

print(Student.schoolName)
```

- Instance Variables
Instance variables are variables which are specific  to a given object and can only be accessed through an object
e.g
```py
class Student:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    def get_marks():
        self.english = 80
        self.maths = 90

juma_obj = Student("Juma", 23)
# access instance variable
print(juma_obj.name) # Juma
print(juma_obj.age) # 23
```


* When an instance/object is created from a class 2 method are executed in the given manner
    - ``__new__()`` method:  used to create an object in memory
    - ``__init__()`` method: initialize the object
- What is __new__? In Python, when you create an object (e.g., obj = MyClass()), Python calls two methods. First it calls __new__ to create the object in memory. Then it calls __init__ to initialize it. By overriding __new__, we intercept the creation process. If _instance already exists, we return it instead of making a new one.
- Why super(ConfigManager, cls)? Since ConfigManager inherits from object (the base Python class), we need to tell Python to actually create the raw object in memory. We call the parent's __new__ method to do the heavy lifting.
- Why pass cls? The __new__ method is implicitly a staticmethod (it doesn't take self because the object doesn't exist yet!). It takes cls (the class itself) so it knows what type of object to create.



# Working with Path module
To get the file path of a module(pthon file) we use the below:
```py
from pathlib import Path

file_path = Path(__file__).resolve()

print(file_path)
```

the output of the  file_path will be it's absolute path including its name e.g filename is app.py it will be: ``/home/username/app.py``


To get the parent directory we use the below:
```py
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent

print(APP_DIR)
```
the output will not contain the file name, it will show the directory in which the file is: ``/home/username/`` 

**Adding file path**
When using Path module, we can just add a path as shown: 

```py
from pathlib import Path

app_setting_dir =  Path.home()/ ".config/devtrack" 
```


# Working with Ollama
python provides ollama package which can be used to interact with ollama API. 
To install ollama python package, first ensure you have python3 > , locall model downloaded using ``ollama pull modelName`` and pip

**Install Ollama**  
- 
```bash
python3 -m pip install ollama
```


1. For MultiChat Conversations
We use: ``ollama.Chat()``
for role-based, multi-turn conversations. It’s great for building assistants with multi-turn interactions and context.

```py
from ollama import Chat

messages = [
    {
        'role': "user", 
        "content": "some message"
    }
]
response = chat(model="model_name", content=messages)

# access the message
print(response.message.content)

# to add context of the conversation
messages.append(response.message)
```
chat is a class imported from ollama
It receives 2 argumetns: 
- model : this is the model you have installed
- content : the message you pass to the model
- ``messages``:  message is a list of dictionaries becuase the chat interface is built for multi-turn conversations. 
- dictionary : for each dictionary in the messages array, it has the keys : ``role`` & ``content``.
- the call to ``chat(model="", message=messages)`` generates a ChatResponse that has multiple attributes. 
use ``response.message.content`` to access the generated answer.
- To keep the context of the current conversation, one can append the answer: ``response.message`` to the ``messages`` array. 

- The chatResponse message body ``response.message`` consist of of the following keys:
- role 
- content
- thinking
- images
- toolName 
- toolCalls

E.g
```bash
```


**Working with Stream**   
At anytime you may want to access partial messages from the chat, we set   ``stream=True``. 

```py
from ollama import Chat

messages = [
    {'role': "user", "content": "some message.."}
]

reponse = chat(model="model name", message=messages, stream=True)

for chunk in stream:
    print(chunk.message.content, end="", flush=True)
```

# Working with  PyMongo
1. **Creating an instance of mongoCient**

The below code is for asynchronous operation when accessing a database:

- install pymongo
```bash
python3 -m pip install pymongo
```

- install dotenv for accessing environment variables/secrets
```bash
python3 -m pip install dotenv
```

```py
from pymongo import AsyncMongoClient
from dotenv import load_dotenv
import os
async def main()
    load_dotenv() # reads the .env file

    # to access the specific env variable use:
    mongo_uri = os.get_env("MONGO_URI")
    client = AsyncMongoClient(mongo_uri)

    try:

        
    except Exception as err:    
        # do something with the error

```

2. **Accessing Database**  
after setting an instance of MongoClient as shown above , we  access a database on the instance as:
```py
movies = client["databasename"] 
```

3. **Accessing Collection**  
Accessing a collection on a database
```py
collection = client["test_collection"]
```

If the provided collection name does not already exist in the database, MongoDB implicitly creates the collection when you first insert data into it.


4. **Creating a collection**  
```py
await client.create_collection("name_of_collection")
```

Example:
```py
async def main():

    load_dotenv() # reads .env and sets variables in os.environ

    url = os.getenv("MONGO_URL")
    if url is None:
        logger.debug("Error: mongo_uri cannot be found!!")
        return False

    logger.debug("mongo connection string: %s", url)

    client = AsyncMongoClient(url)

    try:
        logger.debug("trying")
        database = client.get_database()
        logger.debug("found database: %s",database)
        movies_collection = database.get_collection("movies")

        # how to query the collection
        query = {"title": "Back to the future"}
        movie = await movies_collection.find_one(query)


        logger.debug("found movie: %s", movie)

        projectdb = client["devtrack"]
        info_collection = projectdb.create_collection("projects_info")
        phase_collection= projectdb.create_collection("projects_phase_subtaks")

        """
        perform queries
        """
        await client.close()

    except Exception as err:
        logger.debug("Error: %s", err)


asyncio.run(main())

```
**Type Hints**  
Type hints define the structure of documents, data types of variables, parameters and function return values

Define a class that inherits from the TypeDict class and must contain all fields of your document. 
The below defines a TypeHint for a collection
```py

from typing import TypeDict
from pymongo.asynchronous.collection import Collection

class Subtask(TypedDict):
    module: str
    description: str
    Status: str


class Phase(TypedDict):
    phase_name: str
    phase_goal: str
    subtasks :List[Subtask]


class ProjectPhase(TypedDict):
    project_id: str
    project: str
    phases: List[Phase]

class ProjectInfo(TypedDict):
    project_id: str  # auto generated primary key by mongo
    project_title: str
    project_owner: str
    project_tags: str
    project_description: str
    project_status: str
    project_priority: str
    project_start_date: str
    project_start_time: str
    project_end_date: str
    project_end_time: str
    

projects_phase_collection: Collection[ProjectPhase] = client.collection("project_phase_subtasks")


```
While it's not necessary to create the database and collection, as this is done automatically when you insert documents. 

**Inserting Documents**  
To insert a record to the database, we do the following:

```py
# using the collection 
devdb = client["devtrack"]
project_collection = devdb["project_info"]

# without TypedDict
await project_collection.insert_one({"project_title": "some name"})

# With TypedDict
from filename import ProjectInfo

await project_collection.insert_one(ProjectInfo(project_data))
```



