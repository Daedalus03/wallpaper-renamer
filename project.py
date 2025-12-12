from gui import GUI

import argparse
from validator_collection import checkers
import re
import git
import os
import sys
import csv
from PIL import Image


# -------------------------
# CONTROL CLASS
# -------------------------

class Control():

    # -------------------------
    # Constructor
    # -------------------------

    def __init__(self, test=False):
        self.main(test)
        if not test:
            GUI(self)


    # -------------------------
    # Setters/Getters
    # -------------------------

    @property
    def gui(self):
        return self._gui


    @gui.setter
    def gui(self, value):
        self._gui = value


    @property
    def images(self):
        return self._images


    @images.setter
    def images(self, value):
        self._images = value


    @property
    def index(self):
        return self._index


    @index.setter
    def index(self, value):
        if not isinstance(value, int):
            raise ValueError
        self._index = value


    @property
    def current_image(self):
        if self.images and 0 <= self.index < len(self.images):
            return self.images[self.index]
        return None


    @property
    def next_image(self):
        if self.images and 0 <= self.index + 1 < len(self.images):
            self.index += 1
            return self.images[self.index]
        return None


    @property
    def previous_image(self):
        if self.images and 0 <= self.index - 1 < len(self.images):
            self.index -= 1
            return self.images[self.index]
        return None


    @property
    def current_resolution(self):
        if self.current_image:
            return f"{self.current_image.width}x{self.current_image.height}"
        return None


    @property
    def current_name(self):
        if self.current_image:
            return os.path.splitext(os.path.basename(self.current_image.filename))[0]
        return None


    @property
    def current_filetype(self):
        if self.current_image:
            return os.path.splitext(self.current_image.filename)[1]
        return None


    @property
    def settings(self):
        return self._settings


    @settings.setter
    def settings(self, value):
        self._settings = value


    @property
    def history(self):
        return self._history


    @history.setter
    def history(self, value):
        self._history = value


    # -------------------------
    # Main
    # -------------------------

    def main(self, test) -> None:
        if not test:
            args = self.validate_args()
            if args.repo:
                self.git_clone(args.repo, args.directory)
        else:
            self.directory = "./test_assets"
        self.settings_load("./assets/settings.csv")
        self.history_load("./assets/history.csv")
        if not test:
            self.images_load(args.directory)
        else:
            self.images_load("./test_assets")


    # -------------------------
    # Directory
    # -------------------------

    # Validate command line arguments
    def validate_args(self) -> argparse.Namespace:
        parser = argparse.ArgumentParser()
        parser.add_argument(
            "-d",
            "--directory",
            default=".",
            required=False,
            help="Directory to clone the repository into"
        )
        parser.add_argument(
            "-r",
            "--repo",
            required=False,
            help="GitHub repository URL"
        )
        args = parser.parse_args()
        if not checkers.is_directory(args.directory):
            sys.exit(f"Invalid directory name.\n{args.directory}")
        args.directory = os.path.abspath(args.directory)
        self.directory = args.directory
        if args.repo and not re.fullmatch(r"https?://github\.com/[\w-]+/[\w-]+\.git", args.repo, re.IGNORECASE):
            sys.exit(f"Invalid GitHub repository URL.\n{args.repo}")
        return args


    # TODO Test function
    # Clone a Git repository
    def git_clone(self, url, directory) -> None:
        try:
            git.Repo.clone_from(url, directory)
        except Exception as e:
            self.gui.show_error(f"Error cloning repository: {e}")


    # -------------------------
    # Settings
    # -------------------------

    # Restore settings from the ./assets/settings.csv file
    def settings_load(self, file) -> None:
        self.settings = dict()
        sources = ["Custom", "Misc"]
        with open(os.path.abspath(file), "r") as settingfile:
            reader = csv.DictReader(settingfile)

            for setting in reader:
                if setting["setting"] == "sources":
                    tmp = setting["value"].replace('"', '').split(',')
                    for source in tmp:
                        sources.append(source)
                    setting["value"] = sources
                self.settings[setting["setting"]] = setting["value"]


    # Save settings to the ./assets/settings.csv file
    def settings_save(self) -> None:
        with open(os.path.abspath("./assets/settings.csv"), "w") as settingfile:
            settings = csv.DictWriter(settingfile, fieldnames=["setting", "value"])
            settings.writeheader()
            for key, value in self.settings.items():
                if key == "sources":
                    value = '"' + ','.join(value[2:]) + '"'
                settings.writerow({"setting": key, "value": value})


    # -------------------------
    # History
    # -------------------------

    # Restore history from the ./assets/history.csv file
    def history_load(self, file) -> None:
        self.history = dict()
        try:
            with open(os.path.abspath(file), "r") as history_file:
                reader = csv.DictReader(history_file)
                for row in reader:
                    self.history[row["old"]] = row["new"]
        except FileNotFoundError:
            print("History file not found. Starting fresh.")


    # Save history to the ./assets/history.csv file
    def history_save(self) -> None:
        with open(os.path.abspath("./assets/history.csv"), "w") as history_file:
            history = csv.DictWriter(history_file, fieldnames=["old", "new"])
            history.writeheader()

            # Write the history to the file
            for old_name, new_name in self.history.items():
                history.writerow({"old": old_name, "new": new_name})

            # Clear history after saving to avoid duplicates
            self.history.clear()


    # -------------------------
    # Image handling
    # -------------------------

    # Load images from the specified directory
    def images_load(self, directory) -> None:
        self.images = []
        self.index = 0
        directory = os.path.abspath(directory)
        for filename in os.listdir(directory):
            if filename.endswith((".png", ".jpg", ".jpeg")):
                if self.settings["show_renamed"] == "False" and (filename in self.history.keys() or filename in self.history.values()):
                    continue
                image = Image.open(os.path.join(directory, filename))
                self.images.append(image)


    # Rename an image file
    def image_rename(self, new_name, test=False) -> None:
        if self.current_image:
            self.history[self.current_name] = new_name + self.current_filetype
            try:
                old_path = os.path.join(self.directory, self.current_name + self.current_filetype)
                new_path = os.path.join(self.directory, new_name + self.current_filetype)
                os.rename(old_path, new_path)
            except Exception as e:
                if not test:
                    self.gui.show_error(f"Error renaming image: {e}")
                else:
                    print(f"Error renaming image: {e}")
        else:
            if not test:
                self.gui.show_error("No image selected to rename.")
            else:
                print("No image selected to rename.")

# -------------------------
# END CONTROL CLASS
# -------------------------


# -------------------------
# Control Constructor Call
# -------------------------

if __name__ == "__main__":
    Control()
