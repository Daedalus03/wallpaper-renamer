import os
import re
from tkinter import Tk, Label, Entry, Canvas, Button, Menu, END
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageOps


# -------------------------
# GUI CLASS
# -------------------------

class GUI():

    # -------------------------
    # Subclasses
    # (based on https://stackoverflow.com/questions/27820178/how-to-add-placeholder-to-an-entry-in-tkinter)
    # -------------------------

    class Custom_Entry(Entry):
        def __init__(self, master=None, placeholder_text="PLACEHOLDER", placeholder_color="grey", **kwargs):
            super().__init__(master, **kwargs)

            self.placeholder = placeholder_text
            self.placeholder_color = placeholder_color
            self.default_fg_color = self["fg"]

            self.bind("<FocusIn>", self.focus_in)
            self.bind("<FocusOut>", self.focus_out)

            self.put_placeholder()

        def put_placeholder(self):
            self.insert(0, self.placeholder)
            self["fg"] = self.placeholder_color

        def focus_in(self, *args):
            if self["fg"] == self.placeholder_color:
                self.delete("0", "end")
                self["fg"] = self.default_fg_color

        def focus_out(self, *args):
            if not self.get():
                self.put_placeholder()


    class Custom_Combobox(ttk.Combobox):
        def __init__(self, master=None, placeholder_text="PLACEHOLDER", placeholder_color="grey", **kwargs):
            super().__init__(master, **kwargs)

            self.placeholder = placeholder_text
            self.placeholder_color = placeholder_color
            self.default_fg_color = self["foreground"]

            self.bind("<FocusIn>", self.focus_in)
            self.bind("<FocusOut>", self.focus_out)

            self.put_placeholder()

        def put_placeholder(self):
            self.set(self.placeholder)
            self["foreground"] = self.placeholder_color

        def focus_in(self, *args):
            if self["foreground"] == self.placeholder_color:
                self.set("")
                self["foreground"] = self.default_fg_color

        def focus_out(self, *args):
            if not self.get():
                self.put_placeholder()


    # -------------------------
    # Constructor
    # -------------------------

    def __init__(self, control):
        self.control = control
        self.control.gui = self
        self.width = 700
        self.height = 800
        self.bg_color = "#333333"
        self.highlight_color = "#545454"
        self.text_color = "#FFFFFF"

        self.init_window()
        self.init_menu()
        self.init_ui()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()


    # Initialize the main window and background
    def init_window(self) -> None:
        self.root = Tk()
        self.root.title("Wallpaper Renamer")
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.resizable(False, False)

        x = (self.root.winfo_screenwidth()/2) - (self.width/2)
        y = (self.root.winfo_screenheight()/2) - (self.height/2)
        self.root.geometry("%dx%d+%d+%d" % (self.width, self.height, x, y))

        # Draw grid background using Canvas
        self.canvas = Canvas(self.root, width=self.width, height=self.height, bg=self.bg_color, highlightthickness=0)
        self.canvas.place(x=0, y=0)
        for i in range(0, self.width, 20):
            self.canvas.create_line(i, 0, i, self.height, fill=self.highlight_color)
        for i in range(0, self.height, 20):
            self.canvas.create_line(0, i, 800, i, fill=self.highlight_color)


    # Initialize the menu bar
    def init_menu(self) -> None:
        self.menu = Menu(self.root)
        self.root.config(menu=self.menu)

        # Placeholders for future menu items

        # # File menu
        # self.filemenu = Menu(self.menu)
        # self.menu.add_cascade(label="File", menu=self.filemenu)
        # self.filemenu.add_command(label="Open File")
        # self.filemenu.add_command(label="Open Folder")
        # self.filemenu.add_command(label="Recent")
        # self.filemenu.add_command(label="Clone from Repository")
        # self.filemenu.add_separator()
        # self.filemenu.add_command(label="Exit", command=self.root.quit)

        # # Edit menu
        # self.editmenu = Menu(self.menu)
        # self.menu.add_cascade(label="Edit", menu=self.editmenu)
        # self.editmenu.add_command(label="Undo")
        # self.editmenu.add_command(label="Redo")

        # # View menu
        # self.viewmenu = Menu(self.menu)
        # self.menu.add_cascade(label="View", menu=self.viewmenu)
        # self.viewmenu.add_command(label="Gallery")
        # self.viewmenu.add_command(label="Settings")

        # Help menu
        self.helpmenu = Menu(self.menu)
        self.menu.add_cascade(label="Help", menu=self.helpmenu)
        self.helpmenu.add_command(label="About", command=lambda: messagebox.showinfo("About", "Wallpaper Renamer v1.0"))
        self.helpmenu.add_command(label="Documentation", command=lambda: messagebox.showinfo("Documentation", "For more information, visit: https://github.com/Daedalus03/wallpaper-renamer"))


    # Initialize the user interface
    def init_ui(self) -> None:
        # Image placeholder
        image = ImageOps.contain(Image.open(os.path.abspath("./assets/placeholder.png")), (580, 600))#.resize((640, 480))
        img = ImageTk.PhotoImage(image=image)
        self.image_label = Label(self.root, image=img)
        self.image_label.image = img
        self.image_label.place(
            x=self.width/2-image.width/2,
            y=(self.height-160)/2-image.height/2,
            width=image.width,
            height=image.height
        )

        # Source selection
        self.style = ttk.Style()
        self.style.theme_create(
            "Custom", parent="alt", settings={
                "Custom.TCombobox": {
                    "configure": {
                        "selectbackground": self.highlight_color,
                        "fieldbackground": self.bg_color,
                        "background": self.bg_color,
                        "foreground": self.text_color,
                        "arrowcolor": self.text_color,
                        "bordercolor": self.text_color
                    },
                    "map": {
                        "fieldbackground": [("readonly", self.bg_color)],
                        "background": [("active", self.text_color)]
                    }
                }
            }
        )
        self.root.option_add("*TCombobox*Listbox.background", self.bg_color)
        self.root.option_add("*TCombobox*Listbox.font", "Courier 10")
        self.root.option_add("*TCombobox*Listbox.foreground", self.text_color)
        self.root.option_add("*TCombobox*Listbox.selectBackground", self.highlight_color)
        self.root.option_add("*TCombobox*Listbox.selectForeground", self.text_color)

        self.style.theme_use("Custom")
        self.source_menu = GUI.Custom_Combobox(
            master=self.root,
            placeholder_text="Source",
            placeholder_color=self.text_color,
            values=self.control.settings["sources"],
            style="Custom.TCombobox",
            state="readonly"
        )
        self.source_menu.bind("<<ComboboxSelected>>", self.on_select)
        self.source_menu.place(x=60, y=640, width=280, height=20)


        # Custom source entry
        self.custom_src_entry = GUI.Custom_Entry(
            self.root,
            placeholder_text="Custom Source",
            font=("Courier", 10), bg=self.bg_color,
            fg=self.text_color,
            placeholder_color=self.text_color,
            selectbackground=self.highlight_color,
            relief="groove",
            validate="key",
            validatecommand=(self.root.register(self.on_validate), "%d", "%S")
        )

        # Resolution label
        self.resolution_label = Label(
            self.root,
            text="Resolution",
            font=("Courier", 10),
            bg=self.bg_color,
            fg=self.text_color,
            relief="groove"
        )
        self.resolution_label.place(x=360, y=640, width=280, height=20)

        # Name input
        self.name_entry = Entry(
            self.root,
            font=("Courier", 10),
            bg=self.bg_color,
            fg=self.text_color,
            selectbackground=self.highlight_color,
            relief="groove",
            validate="key",
            validatecommand=(self.root.register(self.on_validate), "%d", "%S")
        )
        self.name_entry.insert(0, "Enter name")
        self.name_entry.place(x=60, y=680, width=580, height=20)

        # Skip button
        self.skip_button = Button(
            self.root,
            text="Skip",
            font=("Courier", 10),
            width=16,
            bg=self.bg_color,
            fg=self.text_color,
            relief="groove",
            highlightbackground=self.highlight_color,
            command=self.on_skip_pressed
        )
        self.skip_button.place(x=60, y=720, width=280, height=20)

        # Rename button
        self.rename_button = Button(
            self.root,
            text="Rename",
            font=("Courier", 10),
            width=16,
            bg=self.bg_color,
            fg=self.text_color,
            relief="groove",
            highlightbackground=self.highlight_color,
            command=self.on_rename_pressed
        )
        self.rename_button.place(x=360, y=720, width=280, height=20)

        if image := self.control.current_image:
            self.update_image(image)
            self.update_resolution()
            self.update_name_entry()
        else:
            self.show_warning("No images loaded")


    # -------------------------
    # Image Handling
    # -------------------------

    # Load the next image
    def load_next(self) -> None:
        if image := self.control.next_image:
            self.update_image(image)
            self.update_resolution()
            self.update_name_entry()
        else:
            self.show_info("No more images available")
            self.rename_button.config(state="disabled")
            self.skip_button.config(state="disabled")


    # Update the displayed image
    def update_image(self, image) -> None:
        img = ImageOps.contain(image, (600, 600))
        imageTK = ImageTk.PhotoImage(image=img)
        if img:
            self.image_label.config(image=imageTK)
            self.image_label.image = imageTK
            self.image_label.place(
                x=self.width/2-img.width/2,
                y=(self.height-160)/2-img.height/2,
                width=img.width,
                height=img.height
            )


    # Update the displayed image resolution
    def update_resolution(self) -> None:
        self.resolution = self.control.current_resolution
        if self.resolution:
            self.resolution_label.config(text=f"Resolution: {self.resolution}")


    # Update the displayed image name
    def update_name_entry(self) -> None:
        self.name_entry.delete(0, END)
        self.name_entry.insert(0, self.control.current_name)


    # -------------------------
    # Events
    # -------------------------

    # Source selection
    def on_select(self, event) -> None:
        value = self.source_menu.get()
        if value == "Custom":
            self.custom_src_entry.place(x=260, y=640, width=180, height=20)
            self.source_menu.place(x=60, y=640, width=180, height=20)
            self.resolution_label.place(x=460, y=640, width=180, height=20)
        else:
            self.custom_src_entry.place_forget()
            self.source_menu.place(x=60, y=640, width=280, height=20)
            self.resolution_label.place(x=360, y=640, width=280, height=20)


    # Skip button pressed
    def on_skip_pressed(self) -> None:
        if self.control.settings["hide_on_skip"] == "True":
            name = f"{self.control.current_name}{self.control.current_filetype}"
            self.control.history[name] = name
        self.load_next()


    # Rename button pressed
    def on_rename_pressed(self) -> None:
        source = self.source_menu.get()
        if source == "Custom":
            source = self.custom_src_entry.get()
        name = self.name_entry.get()
        if not name:
            self.show_error("Please enter a name.")
        self.control.image_rename(re.sub(r'[//:*?"<>|]', "", f"{source}_{self.control.current_resolution}_{name}".replace(" ", "_")))
        self.load_next()


    # Validate name and custom source entry
    def on_validate(self, d, S) -> bool:
        if d == "1" and re.match(r'[//:*?"<>|]', S):
            self.root.bell()
            return False
        else:
            return True


    # Window close event
    def on_close(self) -> None:
        self.control.settings_save()
        self.control.history_save()
        self.root.destroy()


    # -------------------------
    # Error Message
    # -------------------------

    def show_info(self, message) -> None:
        messagebox.showinfo("Information", message)


    def show_warning(self, message) -> None:
        messagebox.showwarning("Warning", message)


    def show_error(self, message) -> None:
        messagebox.showerror("Error", message)

# -------------------------
# END GUI CLASS
# -------------------------
