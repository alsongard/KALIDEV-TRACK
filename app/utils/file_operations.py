"""
file_operation.py

Purpose:
    Provides the class FileManager is used to provide methods that load, read, write, update and delete files, to be specific json files


Exports:
    FileManager

"""
import logging
from send2trash import send2trash
import json, os, tempfile
import uuid
from rich.logging import RichHandler
from pathlib import Path
import shutil

logger = logging.getLogger(__name__)
class FileManager():
    """
    The class FileManager is used to provide methods that load, read, write, update and delete files, to be specific json files

    Attributes:
        data_array[]: An empty array 

    Example:
        >>> fileManager = FileManager()
        >>> fileManager.read_project_directories() # read project_data.json file in APP_FOLDER
    """

    def __init__(self):
        home = os.path.expanduser("~")
        self.app_folder = home + "/PROJECTS"

        logger.info("FileManager instance created")




    def read_project_directories(self):
        """
        Read all projects files for each directory in PROJECTS directory
        
        Args: 
            self:  declare to which instance it belongs to(seperation)
            self.data_array (array) : holds the project info
        Returns:
            A list of dictionaries, for each project. with keys: 
            userId, project_title, project_owner, project_tags, project_description, project_status, project_priority, project_start_date, project_start_time, project_end_date, project_end_time (all str).
            Or an empty array if no project is found

        Example:
            >>> 
        
        """
        self.data_array = []
        logger.info("readProjectDirs called - reading project data fles in ~/PROJECTS")

        home_dir = os.path.expanduser("~")
        app_project_folder = home_dir+"/"+"PROJECTS"
        logger.debug("Resolved project directory: %s", app_project_folder)
        if os.path.exists(app_project_folder): # path exists /home/user/PROJECTS
            
            with os.scandir(app_project_folder) as user_projects_folders: # retrieves list of dirs
            # print("user_projects_folders") # user_projects_folders
            # print(user_projects_folders) # <posix.ScandirIterator object at 0x7f81a6d94c30   
            
                for item in user_projects_folders:
                # print(f"this is item: {item}") # this is item: <DirEntry 'KALIDEV-track'>
                    if item.is_dir(): # item is not a file continue
                        
                        # set project path
                        project_folder_path  = os.path.join(app_project_folder,item)
                        # print(f"project_folder_path: {project_folder_path}") # project_folder_path: /home/alson-kali/PROJECTS/KALIDEV-track
                        
                        # list files and directories
                        get_all_files_dirs = os.listdir(os.path.join(app_project_folder,item))
                        # print(get_all_files_dirs)
                        for item in get_all_files_dirs: 
                            if os.path.isfile(os.path.join(project_folder_path, item)):  # project_data.json | project_task.json
                                # print(f"Project Dir: {project_folder_path} and Found file: {item}") # Found file: project_data.json
                                logger.debug("Project directory: %s and found file %s", project_folder_path, item)
                                if item == "project_data.json":
                                    # print('Success in founding project_data.json') # testing:working
    
                                    # read the data in the file: json files
                                    

                                    # data = self._read_json(os.path.join(project_folder_path, item), {})
                                    # data = self._ensure_project_id(os.path.join(project_folder_path, item))
                                    data = self._ensure_project_id(project_folder_path)
                                    if len(data.keys()) == 0:
                                        continue

                                    self.data_array.append(data)
            user_projects_folders.close() # close to release memory

            # lgger.debug(self.data_array)
            logger.debug("lenght of data array: %s", len(self.data_array))
            return self.data_array
        else: 
            logger.warning("Project folder: %s does not exist", app_project_folder)
            self.create_app_folder()
            return self.data_array
            # list everything in folder:~/username/PROJECTS
    
    
    def create_app_folder(self) -> int:
        """
        The method is used to create a PROJECT directory in home directory for the user

        Args:
            None

        Returns:
            0: integer which shows the success of the operation
        """
        home_director = os.path.expanduser("~")
        
        os.mkdir(home_director+"/" + "PROJECTS")     
        return 0        


    def create_project_folder(self, project_name) -> bool | dict:
        """
        The method create_project_folder is used to create a project directory  in the APP_PROJECT directory
        
        Args:
            - project_name : the  name of the new project which is used to create the new project directory
        """
        logger.info("Method create_project_folder executed")
        logger.debug("Creating project folder: %s", project_name)

        try:
            # creates the app directory if not exist
            if not os.path.exists(self.app_folder):
                logger.debug("Creating APP folder!")
                self.create_app_folder() 
            
            # create project directory
            folder_path=self.app_folder + "/"+project_name

            # check if project exist 
            if os.path.exists(folder_path): # project already exist
                return  {"message": "project already exist"}
            else: 
                os.mkdir(folder_path)
                return True
        except: 
            logger.debug("Unknown error occured while trying to create project folder!! Contact Support Team")
            return False


    def _write_json_atomic(self, path:Path, data: dict):
        """
        Method _write_json_atomic is used for safely writting data to disk
        """
        logger.info("Method _write_json_atomic executing!")
        logger.debug("Project path: %s", path)

        # backup before reading: already  existing projects
        if path.exists(): # returns true if dir/file exists
            try:
                shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
            except OSError as err:
                logger.warning("Could not create backup for %s: %s", path, err)
                   
        # Serialize data first
        payload = json.dumps(data, indent=4, default=str)
        # logger.debug("payload: %s", payload)
        # Write to Temp file in the same directory (same filesystem = atomic rename)
        fd, tmp_path = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        logger.debug("fd: %s", fd)
        logger.debug("tmp_path: %s", tmp_path)

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno()) # force to disk before rename
            os.replace(tmp_path, path) # atomic on POSIX & windows

        except Exception as err:
            logger.debug("encountered error: %s", err)
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                os.rmdir(path.parent)
            raise


    def _read_json(self, mypath: str, fallback):
        """
        Pure read. Returns `fallback` if the file is missing, corrupt or unreadable.
        Recovers from `.bak` if a corrupt file is found and a backup exists.
        """
        path = Path(mypath)
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return fallback
        except json.JSONDecodeError as e:
            logger.error("Corrupt JSON in %s: %s (line %s, col %s)",
                        path, e.msg, e.lineno, e.colno)
            bak = path.with_name(path.name + ".bak")
            if bak.exists():
                try:
                    data = json.loads(bak.read_text(encoding="utf-8"))
                    logger.warning("Recovered %s from %s", path, bak)
                    return data
                except json.JSONDecodeError:
                    logger.error("Backup %s is also corrupt", bak)
            return fallback
        except OSError as e:
            logger.error("Could not read %s: %s", path, e)
            return fallback


    def _ensure_project_id(self, project_dir: str) -> dict:
        """
        Ensure a project's files have a matching project_id.

        Reads project_data.json (in `project_dir`). If it has no project_id,
        a UUID is generated and written back to project_data.json and
        project_task.json (if present). Returns the (possibly updated)
        project_data dict.
        """
        data_path  = f"{project_dir}/project_data.json"
        tasks_path = f"{project_dir}/project_task.json"   # keep consistent with the rest of the app

        project_data = self._read_json(data_path, fallback={})
        if not project_data: # will be commented later
            return project_data                           # missing or unreadable

        if project_data.get("project_id"):
            return project_data                           # already migrated

        title = project_data.get("project_title")
        if not title:
            logger.warning("Skipping migration for %s: no project_title", data_path)
            return project_data

        new_id = uuid.uuid5(uuid.NAMESPACE_DNS, title).hex
        project_data["project_id"] = new_id
        self._write_json_atomic(Path(data_path), project_data)
        logger.info("Migrated %s → project_id=%s", data_path, new_id)

        # migrate the tasks file too, if it exists
        if Path(tasks_path).is_file():
            tasks = self._read_json(tasks_path, fallback={})
            if tasks and not tasks.get("project_id"):
                tasks["project_id"] = new_id
                self._write_json_atomic(Path(tasks_path), tasks)
                logger.info("Migrated %s → project_id=%s", tasks_path, new_id)

        return project_data


    def write_project_details(self, project_name, data) -> bool:
        """
        The method write_project_details is used to save the data in PROJECTS/project_name directory to  project_data.json file

        Args:
            project_name (string): name of the project which correlates to the new directory created
            data (dict) : a dictionary containing the project details
        
        Returns:
            Boolean:
                True: show operation success
                False: show operation failed
        """
        logger.info("Method write_project_details executed:")
        project_path_folder = self.app_folder + "/" + project_name
        if not os.path.exists(project_path_folder): # for this condition to run, it would mean create_project_folder failed (above method)
            logger.debug("project_path folder not found: %s", project_path_folder)
            return False
        
        try:
            filepath = Path(project_path_folder + "/project_data.json")
            
            self._write_json_atomic(filepath, data=data)
            logger.debug("project data saved successfully to project_data.json file")
            return True
        except  Exception as error:
            logger.debug("Error while saving project data: %s ", error) 
            return False


    def create_project_task_file(self, project_name, the_project_id):
        """
        Method create_project_task_file is used to create a project_task.json file in project directory in APP_FOLDER

        Args:
            - project_name : name of the new project whose directory is in APP_FOLDER
        """
        logger.info("Method create_project_task_file executed")
        project_path_folder = self.app_folder + "/" + project_name

        if not os.path.exists(project_path_folder):
            return False
        new_tasks_dictionary = {
            "project": project_name,
            "project_id": the_project_id,
            "phases" : []  
        }

        file_path = project_path_folder + "/project_task.json" 
        try:
            with open(file_path, "w") as file:
                json.dump(new_tasks_dictionary, file)
                logger.debug("Success creating project_task file: %s", file_path)
        except Exception as error:
            logger.debug("Error creating project_task file: %s", file_path)
        

    def read_project_task_file(self, project_name, project_id):
        """
        Load a project's task file from disk into memory.

        Reads ``PROJECTS/<project_name>/project_tasks.json``, parses the JSON,
        and stores the phase list on ``self.tasks_data``. The return value
        mirrors the stored attribute, so the caller can use either without
        a second disk read.

        Args:
            project_name (str):
            Name of the project. Resolves to the directory
            ``PROJECTS/<project_name>/`` under the app data folder.

            project_id (str):
            Unique key from project_info used as a Foreign key
            in phase data

        Returns:
            dict: A dictionary with the following. 
            
            .. code-block:: python

                {
                    "project": str, # name of the project, 
                    "project_id": str, # uuid5() generated secret key
                    "phases: [ # a list of dictionary , with the dictionary having the following 
                        {
                            "phase name": str, # name of the phase
                            "phase goal": str, # goal of the pahse
                            "subtasks": [       # list of subtask dicts
                                {
                                    "module name": str,   # e.g. "db.sql"
                                    "module description": str,   # what the subtask does
                                    "status": str,        # "pending" | "completed" | ...
                                    "status_note": str,   # optional free-text note
                                }
                            ]
                        }, 
                        { ....}
                    ]
                }

            Returns ``{}`` if the file exists but contains no phases.

        Raises:
            FileNotFoundError: If ``project_tasks.json`` does not exist.
            json.JSONDecodeError: If the file exists but is not valid JSON.
            PermissionError: If the file cannot be read.

        Side Effects:
            Sets ``self.tasks_data`` to the same dictionary that is returned.

        Example:
            >>> reader = ReadWriteUpdateDeleteFileOperations()
            >>> tasks = reader.read_project_task_file("NestJS_Docs")
            >>> tasks["phases"]
            {'phase name': 'some string', ...}, {'phase name': 'some string', ...}
        """
        
        logger.info("read_project_task_file method executed")
        # need to add checker for checking if project_id not exist, however this is countered by _ensure_project_id as to access
        # projects tasks one must access project_info first
        # if project_id is None: 
        #     logger.debug("project_id cannot be empty")
        #     return 


        task_data = {}
        project_dir = self.app_folder + "/" + project_name
        logger.debug("project_dir : %s", project_dir)
        if os.path.exists(project_dir): # project directory exists
            logger.debug("project dir exists: %s", project_dir)
            file_name = project_dir + "/project_task.json"
            if os.path.exists(file_name): # check if file name exist
                # read project_tasks file
                logger.debug("filename exists: %s", file_name)
                try:
                    with open(file_name, 'r') as file:
                        task_data = json.load(file)
                        return task_data
                except Exception as error:
                    logger.debug("Error reading project_task file: %s", error)
            else:
                logger.debug("file project_task.json does not exist in: %s", file_name)
                # create project_taskf_file
                self.create_project_task_file(project_name, project_id)
                return {
                    "project": project_name,
                    "project_id": project_id,
                    "phases" : []  
                }
        # if (len(task_data) > 0): # using len  on dictionary to check key properties if it's zero task file is empty
        return task_data 


    def read_single_project_data(self, project_name) -> dict:
        """
        Read and parse the project_data.json file for a single project.

        Args:
            project_name: The sub-directory name under the PROJECTS directory.

        Returns:
            A dictionary with the following keys:
                - userId (str)
                - project_id (str)
                - project_title (str)
                - project_owner (str)
                - project_tags (str)
                - project_description (str)
                - project_status (str)
                - project_priority (str)
                - project_start_date (str)
                - project_start_time (str)
                - project_end_date (str)
                - project_end_time (str)

            An empty dictionary if the file is not found or contains no data.

        Raises:
            json.JSONDecodeError: If the file exists but contains invalid JSON.
        """
        home_dir = os.path.expanduser("~")
        # print(f"home_dir: {home_dir}")
        # print(f"project_name: {project_name}")

        project_directory_path = home_dir+"/"+"PROJECTS/"+project_name
        # print(f"project_directory_path: {project_directory_path}")
        try:
            if (os.path.exists(project_directory_path)):
                # check if file exist
                with  os.scandir(project_directory_path) as entries:# the os.scandir() method returns an iterator of os.dirEntry objects
                    for dirEntry in entries:
                        if dirEntry.is_file:
                            file_name = dirEntry.name
                            # print(f"File_name: {file_name}")
                            file_path=project_directory_path+"/"+file_name
                            with open(file_path, "r") as file:
                                data = json.load(file)
                                logger.debug("this is data in read_single_project_data: %s", data)
                                return data
                        else:
                            return {}

        except: 
            logger.debug("An error occured while reading project details file for : %s", project_name)
            return {}
            
                    
    def update_project_tasks(self, projectName, data) -> bool:
        """
        The method update_project_tasks is used to update the project phases and subtasks (project_task.json)

        Args: 
            projectName(string) : name of the project
            data(dict): Dictionary object of the data being updated
        
        Returns:
            Boolean: 
                - True: Operation Success
                - False: Operation Failed
        """
        project_name = projectName
        project_data = data

        project_directory_path = self.app_folder  + "/"+project_name
        logger.debug("project_directory_path: %s", project_directory_path)
        logger.debug("updating project_data: %s", project_data)

        if os.path.exists(project_directory_path): # check if file exist
            with os.scandir(project_directory_path) as entries:# the os.scandir() method returns an iterator of os.dirEntry objects
                for dirEntry in entries:
                    if dirEntry.is_file and dirEntry.name == "project_task.json":
                        file_name = dirEntry.name
                        file_path=project_directory_path+"/"+file_name
                        with open(file_path, "w") as file:
                            json.dump(data, file)
                            break
                    
                
            
            return True # show status of above operation: success
        else:
            return False # show status of above operation: false


    def delete_project(self, project_name) -> bool:
        """
        Method delete_project is used to delete a project
        """

        project_directory_path = self.app_folder  + "/" +project_name
        try:
            if os.path.exists(project_directory_path):
                logger.debug("project folder found: %s", project_directory_path)
                send2trash(f"{project_directory_path}")
                return True
            else:
                return False
        except Exception :
            return False




"""
this is data from task file
{
    'project': 'my-app', 
    'phases': [
        {
            'name': 'Database schema seup (SQL Tables)',
            'goal': 'All tables created and ready for TypeORM integration.', 
            'subtasks': [
                {   
                    'subtaskname': 'Module', 
                    'description': 'Master database initialization(schema creation, UUID extensions)', 
                    'status': 'pending'
                }
            ]
        }
    ]

"""