### 🐳 `docker_manager` ─ A Docker Utility CLI

**`docker_manager`** is a simple yet powerful command-line interface (CLI) to manage your Docker containers, images, networks, and volumes with ease. 
Designed for clarity and efficiency, this utility helps you quickly view and clean up your Docker environment without typing long commands.

### ✨ **Features**

  * **Containers**: View, stop, and remove running or all containers.
  * **Images**: List or remove specific images, or purge all images from your system.
  * **Networks**: See and remove user-defined networks.
  * **Volumes**: List and remove user-defined volumes.
  * **Purge**: A one-stop command to clean up your entire Docker environment by removing all containers, networks, and volumes.
  * **Intuitive Design**: Uses `rich` for colorful, easy-to-read tables and `typer` for a clean, intuitive command structure.

-----

#### **Build and Installation**

```bash
# virtual environment
uv venv .venv --python 3.12
source .venv/bin/activate
 
uv pip install docker typer rich

# Making it an Executable

uv pip install pyinstaller
python -m PyInstaller --onefile docker_manager.py

    ├── build
    │   └── docker_manager
    ├── dist
    │   └── docker_manager  <--- executable
    ├── docker_manager.py
    ├── README.md
    └── .gitignore

# run the executable 
./dist/docker_manager --help

```

-----

#### **Use Cases**

```bash

$ ./dist/docker_manager

Usage: docker_manager [OPTIONS] COMMAND [ARGS]...                                                                                            
                                                                                                                                              
 A command-line tool to manage Docker containers, images, networks, and volumes.                                                              
                                                                                                                                             
╭─ Commands ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ containers   Manage Docker containers.                                                                                                     │
│ images       Manage Docker images.                                                                                                         │
│ networks     Manage Docker networks.                                                                                                       │
│ volumes      Manage Docker volumes.                                                                                                        │
│ purge        Stops all containers and removes all containers, networks, and volumes.                                                       │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

$ ./dist/docker_manager containers --help
                                                                                                                                              
 Usage: docker_manager containers [OPTIONS]                                                                                                   
                                                                                                                                              
 Manage Docker containers.                                                                                                                    
                                                                                                                                              
╭─ Options ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --all     -a            Show all containers, including stopped ones.                                                                       │
│ --stop    -s      TEXT  Stop a container by ID or name.                                                                                    │
│ --remove  -r      TEXT  Remove a container by ID or name.                                                                                  │
│ --help                  Show this message and exit.                                                                                        │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯


$ ./dist/docker_manager containers -a  # # Show all containers, including stopped ones.

                          Docker Containers                           
┏━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┓
┃ ID           ┃ Name          ┃ Image              ┃ Status ┃ Ports ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━┩
│ ab0b4b15abe6 │ focused_curie │ hello-world:latest │ exited │       │
└──────────────┴───────────────┴────────────────────┴────────┴───────┘


## For complete cleanup use following 2 commands 

$ ./dist/docker_manager purge -y      # Stops all containers and removes all containers, networks, and volumes
$ ./dist/docker_manager images -a -y  # Skip the confirmation prompt and Remove all images, including untagged ones

```
