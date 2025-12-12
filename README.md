# Wallpaper Renamer

## Description

### Summary

The **Wallpaper Renamer** is a Python desktop application designed to simplify the organization of large amounts of image files, especially wallpapers. It iterates on a previous project, which focused on renaming directory contents to remove spaces or specific patterns for terminal efficiency.

Downloading images often results in folders filled with nondescript filenames (e.g., `image001.jpg`). This application provides a graphical interface to view images one by one and rename them using a consistent naming convention: **Source_Resolution_Name.ext**.

### Usage

1. **Command Line Launch:** Users can launch the program with specific arguments. The `-d` argument specifies a local directory to load images from. The `-r` argument accepts a GitHub repository URL; if provided, the application will automatically clone the repository into the target directory before processing, making it easy to pull new assets from remote sources.
2. **Visual Interface:** Once loaded, the user is presented with a window displaying the current image, automatically scaled to fit the view.
3. **Metadata Entry:** The program extracts the image resolution automatically. The user selects a "Source" (e.g., Reddit) from a configurable dropdown or enters a custom source. Finally, the user types a descriptive name.
4. **Action:** Clicking "Rename" applies the new format and advances to the next image. Users can also "Skip" images that do not require renaming.
5. **Persistence:** The application tracks renamed files in a history log to prevent redundancy and saves user preferences (such as custom sources) between sessions.

### File Descriptions

The project follows a modular structure, separating the core logic and the user interface into separeate files using OOP.

#### `project.py`

This is the main entry point and the "controller" of the application. It contains the `Control` class, which contains the backend logic.

* **Initialization & Arguments:** It uses `argparse` to handle command-line inputs. It validates the target directory and uses `validator_collection` to ensure provided GitHub URLs are valid before attempting to clone them using `gitpython`.
* **State Management:** The class maintains the list of loaded images, the current index, and provides getters for the current image's resolution, filename, and file extension.
* **File Operations:** It handles all interactions with the file system, including loading images via `PIL`, performing the actual `os.rename` operation, and reading/writing to the CSV files located in the `assets` folder.
* **History & Settings:** The `settings_load` and `history_load` methods ensure that previous user configurations and renamed files are remembered, while `history_save` ensures that the session's work is recorded upon exit. This relies on csv files instead of json because of personal preference.

#### `gui.py`

This file defines the `GUI` class, which handles the presentation layer using the `tkinter` library.

* **Custom Widgets:** To improve user experience, it includes nested classes `Custom_Entry` and `Custom_Combobox`. These classes extend standard tkinter widgets to support placeholder text (e.g., displaying "Enter name"), a feature not natively supported in tkinter. These widgets are based on the top answer of this Stack Overflow post (<https://stackoverflow.com/questions/27820178/how-to-add-placeholder-to-an-entry-in-tkinter>)
* **Layout:** It initializes the main window and draws a custom grid background using a `Canvas` to give the application a technical aesthetic. It arranges widgets for the image display, source selection, and input fields.
* **Image Handling:** It uses `PIL.ImageOps.contain` to resize images dynamically, ensuring they fit within the 600x600 display area without distorting their aspect ratio.
* **Event Handling:** This file processes user actions. It validates input to prevent illegal characters in filenames (using regex) and communicates with the `Control` object to trigger renames or skips. It also updates the UI dynamically when the "Custom" source option is selected, revealing an additional input field.

#### `test_project.py`

This file contains the unit test suite for the application, designed to be run with `pytest`.

* **Headless Testing:** It utilizes a specific `test=True` flag in the `Control` class constructor. This allows the backend logic to initialize without spawning the GUI window, enabling automated testing of core functions.
* **Functionality Checks:** The tests verify critical components:
  * `test_history_load` and `test_settings_load` ensure CSV data is parsed correctly into Python dictionaries.
  * `test_images_load` verifies that the application correctly populates the image list from a directory.
  * `test_image_rename` renames a test image, verifies the file system change using `os.path.exists`, and then immediately reverses the rename to restore the test environment to its original state.
