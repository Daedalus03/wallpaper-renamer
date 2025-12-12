import os
from project import Control


def test_history_load():
    project = Control(test=True)
    project.history_load("./assets/history.csv")
    assert project.history is not None
    assert isinstance(project.history, dict)


def test_settings_load():
    project = Control(test=True)
    project.settings_load("./assets/settings.csv")
    assert project.settings is not None
    assert isinstance(project.settings, dict)


def test_images_load():
    project = Control(test=True)
    project.images_load("./test_assets")
    assert project.images is not None
    assert isinstance(project.images, list)


def test_image_rename():
    if os.path.exists("./test_assets/renamed.png") and not os.path.exists("./test_assets/test.png"):
        os.rename("./test_assets/renamed.png", "./test_assets/test.png")

    project = Control(test=True)
    project.images_load("./test_assets")
    original_name = project.current_name
    project.image_rename("renamed", test=True)
    assert not os.path.exists(f"./test_assets/{original_name}.png")
    assert os.path.exists("./test_assets/renamed.png")

    # Undo rename
    os.rename("./test_assets/renamed.png", "./test_assets/test.png")
