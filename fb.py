from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static, Input, ListItem, ListView
from textual.containers import Vertical
from textual.binding import Binding
from textual.screen import ModalScreen
from pathlib import Path
import shutil
import subprocess
import sys
import json
import os


class ConfirmDialog(ModalScreen):
    """A modal dialog for confirming dangerous operations."""
    
    BINDINGS = [
        Binding("y", "confirm", "Yes"),
        Binding("n", "cancel", "No"),
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def __init__(self, message: str):
        super().__init__()
        self.message = message
    
    def compose(self) -> ComposeResult:
        with Vertical(id="confirm_container"):
            yield Static(self.message, id="confirm_message")
            yield Static("Press Y to confirm, N or Escape to cancel", id="confirm_prompt")
    
    def action_confirm(self):
        """Confirm the action."""
        self.dismiss(True)
    
    def action_cancel(self):
        """Cancel the action."""
        self.dismiss(False)


class NewDirDialog(ModalScreen):
    """A modal dialog for creating a new directory."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def compose(self) -> ComposeResult:
        with Vertical(id="newdir_container"):
            yield Static("Create new directory:", id="newdir_label")
            yield Input(placeholder="Enter directory name...", id="newdir_input")
    
    def on_mount(self):
        """Focus the input when mounted."""
        input_widget = self.query_one("#newdir_input", Input)
        input_widget.focus()
    
    def on_input_submitted(self, event: Input.Submitted):
        """Handle name submission."""
        dir_name = event.value.strip()
        if dir_name:
            self.dismiss(dir_name)
        else:
            self.dismiss(None)
    
    def action_cancel(self):
        """Cancel the dialog."""
        self.dismiss(None)


class RenameDialog(ModalScreen):
    """A modal dialog for renaming a file or directory."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def __init__(self, current_name: str):
        super().__init__()
        self.current_name = current_name
    
    def compose(self) -> ComposeResult:
        with Vertical(id="rename_container"):
            yield Static(f"Rename: {self.current_name}", id="rename_label")
            yield Input(value=self.current_name, placeholder="Enter new name...", id="rename_input")
    
    def on_mount(self):
        """Focus the input when mounted."""
        input_widget = self.query_one("#rename_input", Input)
        input_widget.focus()
        # Select all text for easy editing
        input_widget.cursor_position = len(self.current_name)
        input_widget.action_cursor_left_word()
        input_widget.action_select_all()
    
    def on_input_submitted(self, event: Input.Submitted):
        """Handle name submission."""
        new_name = event.value.strip()
        if new_name and new_name != self.current_name:
            self.dismiss(new_name)
        else:
            self.dismiss(None)
    
    def action_cancel(self):
        """Cancel the dialog."""
        self.dismiss(None)


def load_config():
    """Load configuration from config file."""
    #config_path = Path.home() / ".filebrowser_config.json"
    config_path = Path("C:/Users/Charl/python_scripts/config/fb.json")
    default_config = {
        "keybinds": {
            "quit": "q",
            "copy": "c",
            "cut": "x",
            "paste": "v",
            "delete": "d",
            "rename": "r",
            "refresh": "b",
            "find": "f",
            "goto": "g",
            "new_dir": "n",
            "go_up": "left",
            "open_item": "right,enter"
        }
    }
    
    # Create default config if it doesn't exist
    if not config_path.exists():
        try:
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print(f"Created default config at: {config_path}")
        except Exception as e:
            print(f"Could not create config file: {e}")
            return default_config
    
    # Load existing config
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
            
            # Merge with defaults in case new keys are added
            if "keybinds" not in config:
                config["keybinds"] = {}
            
            # Add any missing keybinds from defaults
            updated = False
            for key, value in default_config["keybinds"].items():
                if key not in config["keybinds"]:
                    config["keybinds"][key] = value
                    updated = True
            
            # Save updated config if we added new keys
            if updated:
                try:
                    with open(config_path, 'w') as f:
                        json.dump(config, f, indent=2)
                    print(f"Updated config with new keybinds: {config_path}")
                except Exception as e:
                    print(f"Could not update config file: {e}")
            
            return config
    except Exception as e:
        print(f"Error loading config, using defaults: {e}")
        return default_config


class RenameDialog(ModalScreen):
    """A modal dialog for renaming a file or directory."""
    
    CSS = """
    RenameDialog {
        align: center middle;
    }
    
    #rename_container {
        width: 70;
        height: 9;
        background: $surface;
        border: thick $primary;
    }
    
    #rename_label {
        dock: top;
        height: 3;
        content-align: center middle;
        background: $panel;
    }
    
    #rename_input {
        margin: 1;
    }
    """
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def __init__(self, current_name: str):
        super().__init__()
        self.current_name = current_name
    
    def compose(self) -> ComposeResult:
        with Vertical(id="rename_container"):
            yield Static(f"Rename: {self.current_name}", id="rename_label")
            yield Input(value=self.current_name, placeholder="Enter new name...", id="rename_input")
    
    def on_mount(self):
        """Focus the input when mounted."""
        input_widget = self.query_one("#rename_input", Input)
        input_widget.focus()
        # Select all text for easy editing
        input_widget.cursor_position = len(self.current_name)
        input_widget.action_cursor_left_word()
        input_widget.action_select_all()
    
    def on_input_submitted(self, event: Input.Submitted):
        """Handle name submission."""
        new_name = event.value.strip()
        if new_name and new_name != self.current_name:
            self.dismiss(new_name)
        else:
            self.dismiss(None)
    
    def action_cancel(self):
        """Cancel the dialog."""
        self.dismiss(None)


class GoToDialog(ModalScreen):
    """A modal dialog for entering a directory path."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def __init__(self, current_path: Path):
        super().__init__()
        self.current_path = ""
    
    def compose(self) -> ComposeResult:
        with Vertical(id="goto_container"):
            yield Static("Go to directory (~ for home, / for root):", id="goto_label")
            yield Input(value=str(self.current_path), placeholder="Enter path...", id="goto_input")
    
    def on_mount(self):
        """Focus the input when mounted."""
        input_widget = self.query_one("#goto_input", Input)
        input_widget.focus()
        input_widget.cursor_position = len(str(self.current_path))
    
    def on_input_submitted(self, event: Input.Submitted):
        """Handle path submission."""
        path_str = event.value.strip()
        if path_str:
            # Expand ~ to home directory
            if path_str.startswith("~"):
                path_str = str(Path.home()) + path_str[1:]
            
            try:
                target_path = Path(path_str).expanduser().resolve()
                if target_path.exists() and target_path.is_dir():
                    self.dismiss(target_path)
                else:
                    self.dismiss("error:not_a_directory")
            except Exception:
                self.dismiss("error:invalid_path")
        else:
            self.dismiss(None)
    
    def action_cancel(self):
        """Cancel the dialog."""
        self.dismiss(None)


class FuzzyFinder(ModalScreen):
    """A modal fuzzy finder for searching files."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("down", "focus_list", "Focus List", show=False),
        Binding("up", "focus_input", "Focus Input", show=False),
    ]
    
    def __init__(self, root_path: Path):
        super().__init__()
        self.root_path = root_path
        self.all_files = []
        
    def compose(self) -> ComposeResult:
        with Vertical(id="finder_container"):
            yield Input(placeholder="Search files...", id="search_input")
            yield ListView(id="results_list")
    
    def on_mount(self):
        """Gather all files when mounted."""
        self.gather_files()
        input_widget = self.query_one("#search_input", Input)
        input_widget.focus()
        self.update_results("")
    
    def gather_files(self):
        """Gather all files and directories from current directory only."""
        try:
            for item in self.root_path.iterdir():
                try:
                    if item.is_dir():
                        self.all_files.append((f"{item.name}/", item))
                    else:
                        self.all_files.append((item.name, item))
                except Exception:
                    continue
        except Exception:
            pass
    
    def fuzzy_match(self, query: str, text: str) -> tuple[bool, int]:
        """Simple fuzzy matching - returns (matched, score)."""
        query = query.lower()
        text = text.lower()
        
        if not query:
            return True, 0
        
        score = 0
        query_idx = 0
        
        for i, char in enumerate(text):
            if query_idx < len(query) and char == query[query_idx]:
                score += 100 - i
                query_idx += 1
        
        if query_idx == len(query):
            return True, score
        return False, 0
    
    def update_results(self, query: str):
        """Update results based on query."""
        try:
            results_list = self.query_one("#results_list", ListView)
            results_list.clear()
            
            matches = []
            for rel_path, full_path in self.all_files:
                matched, score = self.fuzzy_match(query, rel_path)
                if matched:
                    matches.append((score, rel_path, full_path))
            
            matches.sort(reverse=True, key=lambda x: x[0])
            
            for _, rel_path, full_path in matches[:50]:
                item = ListItem(Static(rel_path))
                item.path = full_path
                results_list.append(item)
        except Exception:
            pass
    
    def on_input_changed(self, event: Input.Changed):
        """Update results as user types."""
        self.update_results(event.value)
    
    def on_input_submitted(self, event: Input.Submitted):
        """Handle Enter key in input - select first result."""
        results_list = self.query_one("#results_list", ListView)
        if len(results_list.children) > 0:
            first_item = results_list.children[0]
            if hasattr(first_item, 'path'):
                self.dismiss(first_item.path)
    
    def action_focus_list(self):
        """Focus the results list."""
        results_list = self.query_one("#results_list", ListView)
        if len(results_list.children) > 0:
            results_list.focus()
    
    def action_focus_input(self):
        """Focus the input field."""
        input_widget = self.query_one("#search_input", Input)
        input_widget.focus()
    
    def on_list_view_selected(self, event: ListView.Selected):
        """Handle selection from list."""
        if hasattr(event.item, 'path'):
            self.dismiss(event.item.path)
        else:
            self.dismiss(None)
    
    def action_cancel(self):
        """Cancel the finder."""
        self.dismiss(None)


class FileBrowser(App):
    """A simple file browser with flat directory navigation."""
    
    CSS_PATH = "filebrowser.tcss"
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("c", "copy", "Copy"),
        Binding("x", "cut", "Cut"),
        Binding("v", "paste", "Paste"),
        Binding("d", "delete", "Delete"),
        Binding("r", "rename", "Rename"),
        Binding("n", "new_dir", "New Dir"),
        Binding("b", "refresh", "Refresh"),
        Binding("f", "find", "Find"),
        Binding("g", "goto", "Go to"),
        Binding("left", "go_up", "Up", show=False),
        Binding("right,enter", "open_item", "Open", show=False),
    ]
    
    def __init__(self):
        super().__init__()
        self.current_path = Path(str(os.getcwd())) #will load in current directory that it's called in
        self.copied_path = None
        self.cut_mode = False  # Track if we're cutting vs copying
        self.config = load_config()
        
        # Override bindings from config if they differ from defaults
        kb = self.config["keybinds"]
        self.BINDINGS = [
            Binding(kb.get("quit", "q"), "quit", "Quit"),
            Binding(kb.get("copy", "c"), "copy", "Copy"),
            Binding(kb.get("cut", "x"), "cut", "Cut"),
            Binding(kb.get("paste", "v"), "paste", "Paste"),
            Binding(kb.get("delete", "d"), "delete", "Delete"),
            Binding(kb.get("rename", "n"), "rename", "Rename"),
            Binding(kb.get("new_dir", "m"), "new_dir", "New Dir"),
            Binding(kb.get("refresh", "r"), "refresh", "Refresh"),
            Binding(kb.get("find", "f"), "find", "Find"),
            Binding(kb.get("goto", "g"), "goto", "Go to"),
            Binding(kb.get("go_up", "left"), "go_up", "Up", show=False),
            Binding(kb.get("open_item", "right,enter"), "open_item", "Open", show=False),
        ]
    
    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(str(self.current_path), id="current_path")
        yield ListView(id="file_list")
        kb = self.config["keybinds"]
        yield Static(
            f"←: Up | →/Enter: Open | {kb.get('copy', 'c')}: Copy | {kb.get('cut', 'x')}: Cut | {kb.get('paste', 'v')}: Paste | "
            f"{kb.get('rename', 'n')}: Rename | {kb.get('new_dir', 'm')}: New Dir | {kb.get('delete', 'd')}: Delete | "
            f"{kb.get('find', 'f')}: Find | {kb.get('goto', 'g')}: Go to | {kb.get('refresh', 'r')}: Refresh | {kb.get('quit', 'q')}: Quit",
            id="status"
        )
        yield Footer()
    
    def on_mount(self):
        """Load initial directory."""
        self.load_directory()
    
    def load_directory(self):
        """Load contents of current directory."""
        file_list = self.query_one("#file_list", ListView)
        file_list.clear()
        
        path_display = self.query_one("#current_path", Static)
        path_display.update(str(self.current_path))
        
        try:
            items = []
            
            # Add directories first
            for item in sorted(self.current_path.iterdir()):
                if item.is_dir():
                    items.append((f"📁 {item.name}/", item, True))
            
            # Then files
            for item in sorted(self.current_path.iterdir()):
                if item.is_file():
                    items.append((f"📄 {item.name}", item, False))
            
            # Add all items to list
            for display_name, path, is_dir in items:
                list_item = ListItem(Static(display_name))
                list_item.path = path
                list_item.is_dir = is_dir
                file_list.append(list_item)
                
        except PermissionError:
            self.update_status("Permission denied")
        except Exception as e:
            self.update_status(f"Error: {str(e)}")
    
    def update_status(self, message: str):
        """Update the status bar message."""
        kb = self.config["keybinds"]
        status = self.query_one("#status", Static)
        status.update(
            f"{message} | ←: Up | →/Enter: Open | {kb.get('copy', 'c')}: Copy | {kb.get('cut', 'x')}: Cut | {kb.get('paste', 'v')}: Paste | "
            f"{kb.get('rename', 'n')}: Rename | {kb.get('new_dir', 'm')}: New Dir | {kb.get('delete', 'd')}: Delete | "
            f"{kb.get('find', 'f')}: Find | {kb.get('goto', 'g')}: Go to | {kb.get('refresh', 'r')}: Refresh | {kb.get('quit', 'q')}: Quit"
        )
    
    def get_selected_item(self):
        """Get the currently selected list item."""
        file_list = self.query_one("#file_list", ListView)
        if file_list.highlighted_child:
            return file_list.highlighted_child
        return None
    
    def action_go_up(self):
        """Go up one directory."""
        if self.current_path.parent != self.current_path:
            self.current_path = self.current_path.parent
            self.load_directory()
            self.update_status("Moved up")
    
    def action_open_item(self):
        """Open the selected item (navigate if directory, open if file)."""
        selected = self.get_selected_item()
        if selected and hasattr(selected, 'path'):
            if hasattr(selected, 'is_dir') and selected.is_dir:
                self.current_path = selected.path
                self.load_directory()
                self.update_status(f"Opened: {selected.path.name}")
            else:
                # Try to open the file with system default application
                try:
                    if sys.platform == 'darwin':  # macOS
                        subprocess.Popen(['open', str(selected.path)])
                    elif sys.platform == 'win32':  # Windows
                        subprocess.Popen(['start', str(selected.path)], shell=True)
                    else:  # Linux and other Unix-like
                        subprocess.Popen(['xdg-open', str(selected.path)])
                    self.update_status(f"Opening: {selected.path.name}")
                except Exception as e:
                    self.update_status(f"Error opening file: {str(e)}")
    
    def on_list_view_selected(self, event: ListView.Selected):
        """Handle double-click or enter on list item."""
        self.action_open_item()
    
    def action_copy(self):
        """Copy the selected file/directory."""
        selected = self.get_selected_item()
        if selected and hasattr(selected, 'path'):
            self.copied_path = selected.path
            self.cut_mode = False
            self.update_status(f"Copied: {self.copied_path.name}")
        else:
            self.update_status("Nothing selected to copy")
    
    def action_cut(self):
        """Cut the selected file/directory for moving."""
        selected = self.get_selected_item()
        if selected and hasattr(selected, 'path'):
            self.copied_path = selected.path
            self.cut_mode = True
            self.update_status(f"Cut: {self.copied_path.name}")
        else:
            self.update_status("Nothing selected to cut")
    
    def action_paste(self):
        """Paste the copied/cut file/directory to current directory."""
        if not self.copied_path:
            self.update_status("Nothing in clipboard")
            return
        
        try:
            new_name = self.copied_path.name
            dest_file = self.current_path / new_name
            
            # If cutting to the same directory, just clear the operation
            if self.cut_mode and self.copied_path.parent == self.current_path:
                self.update_status("Cut cancelled (same directory)")
                self.copied_path = None
                self.cut_mode = False
                return
            
            # Add number suffix if file exists (only for copy, not for cut)
            if not self.cut_mode:
                counter = 1
                while dest_file.exists():
                    stem = self.copied_path.stem
                    suffix = self.copied_path.suffix
                    new_name = f"{stem}_{counter}{suffix}" if suffix else f"{stem}_{counter}"
                    dest_file = self.current_path / new_name
                    counter += 1
            
            # Perform the operation
            if self.cut_mode:
                # Move the file/directory
                shutil.move(str(self.copied_path), str(dest_file))
                self.update_status(f"Moved: {dest_file.name}")
                self.copied_path = None
                self.cut_mode = False
            else:
                # Copy the file/directory
                if self.copied_path.is_file():
                    shutil.copy2(self.copied_path, dest_file)
                else:
                    shutil.copytree(self.copied_path, dest_file)
                self.update_status(f"Pasted: {dest_file.name}")
            
            self.load_directory()
        except Exception as e:
            self.update_status(f"Error pasting: {str(e)}")
    
    def action_delete(self):
        """Delete the selected file/directory."""
        selected = self.get_selected_item()
        if not selected or not hasattr(selected, 'path'):
            self.update_status("Nothing selected to delete")
            return
        
        path = selected.path
        item_type = "directory" if path.is_dir() else "file"
        message = f"Delete {item_type}: {path.name}?"
        
        self.push_screen(ConfirmDialog(message), lambda confirmed: self.handle_delete_result(path, confirmed))
    
    def handle_delete_result(self, path: Path, confirmed: bool):
        """Handle the result from delete confirmation."""
        if not confirmed:
            self.update_status("Delete cancelled")
            return
        
        try:
            if path.is_file():
                path.unlink()
            else:
                shutil.rmtree(path)
            
            self.update_status(f"Deleted: {path.name}")
            self.load_directory()
        except Exception as e:
            self.update_status(f"Error deleting: {str(e)}")
    
    def action_rename(self):
        """Rename the selected file/directory."""
        selected = self.get_selected_item()
        if not selected or not hasattr(selected, 'path'):
            self.update_status("Nothing selected to rename")
            return
        
        self.push_screen(RenameDialog(selected.path.name), lambda new_name: self.handle_rename_result(selected.path, new_name))
    
    def action_new_dir(self):
        """Create a new directory in the current path."""
        self.push_screen(NewDirDialog(), self.handle_new_dir_result)
    
    def handle_new_dir_result(self, dir_name: str | None):
        """Handle the result from new directory dialog."""
        if dir_name:
            try:
                new_path = self.current_path / dir_name
                if new_path.exists():
                    self.update_status(f"Error: {dir_name} already exists")
                else:
                    new_path.mkdir(parents=True)
                    self.update_status(f"Created directory: {dir_name}")
                    self.load_directory()
            except Exception as e:
                self.update_status(f"Error creating directory: {str(e)}")
    
    def handle_rename_result(self, old_path: Path, new_name: str | None):
        """Handle the result from rename dialog."""
        if new_name:
            try:
                new_path = old_path.parent / new_name
                if new_path.exists():
                    self.update_status(f"Error: {new_name} already exists")
                else:
                    old_path.rename(new_path)
                    self.update_status(f"Renamed to: {new_name}")
                    self.load_directory()
            except Exception as e:
                self.update_status(f"Error renaming: {str(e)}")
    
    def action_refresh(self):
        """Refresh the current directory."""
        self.load_directory()
        self.update_status("Refreshed")
    
    def action_find(self):
        """Open the fuzzy finder."""
        self.push_screen(FuzzyFinder(self.current_path), self.handle_find_result)
    
    def action_goto(self):
        """Open the go to directory dialog."""
        self.push_screen(GoToDialog(self.current_path), self.handle_goto_result)
    
    def handle_goto_result(self, result):
        """Handle the result from go to dialog."""
        if isinstance(result, Path):
            self.current_path = result
            self.load_directory()
            self.update_status(f"Navigated to: {result}")
        elif result == "error:not_a_directory":
            self.update_status("Error: Not a valid directory")
        elif result == "error:invalid_path":
            self.update_status("Error: Invalid path")
    
    def handle_find_result(self, selected_path: Path | None):
        """Handle the result from fuzzy finder."""
        if selected_path and selected_path.exists():
            # If it's a directory, navigate to it
            if selected_path.is_dir():
                self.current_path = selected_path
                self.load_directory()
                self.update_status(f"Opened: {selected_path.name}")
            else:
                # If it's a file, highlight it in the current list
                file_list = self.query_one("#file_list", ListView)
                for idx, item in enumerate(file_list.children):
                    if hasattr(item, 'path') and item.path == selected_path:
                        file_list.index = idx
                        break
                self.update_status(f"Selected: {selected_path.name}")
        elif selected_path is None:
            self.update_status("Search cancelled")
if __name__ == "__main__":
    print("Starting file browser...")
    
    # Create default CSS file if it doesn't exist
    css_path = Path("filebrowser.tcss")
    print(f"Checking for CSS file at: {css_path.absolute()}")
    
    if not css_path.exists():
        print("Creating default CSS file...")
        default_css = """/* File Browser Styles */

Screen {
    background: $surface;
}

#current_path {
    height: 3;
    background: $panel;
    padding: 1;
    border-bottom: solid $primary;
    content-align: center middle;
}

#file_list {
    width: 100%;
    height: 1fr;
    border: solid $primary;
}

#status {
    height: 3;
    background: $panel;
    padding: 1;
    border-top: solid $primary;
}

/* Dialog Styles */
FuzzyFinder, GoToDialog, RenameDialog, NewDirDialog, ConfirmDialog {
    align: center middle;
}

#finder_container, #goto_container, #rename_container, #newdir_container, #confirm_container {
    width: 80;
    height: 25;
    background: $surface;
    border: thick $primary;
}

#goto_container, #rename_container, #newdir_container, #confirm_container {
    height: 9;
    width: 70;
}

#confirm_container {
    height: 11;
}

#search_input, #goto_input, #rename_input, #newdir_input {
    margin: 1;
}

#confirm_message {
    height: 3;
    content-align: center middle;
    padding: 1;
}

#confirm_prompt {
    height: 3;
    content-align: center middle;
    padding: 1;
    background: $panel;
}

#results_list {
    height: 1fr;
    margin: 0 1 1 1;
}

#finder_container #search_input {
    dock: top;
}

#goto_label, #rename_label, #newdir_label {
    dock: top;
    height: 3;
    content-align: center middle;
    background: $panel;
}
"""
        try:
            with open(css_path, 'w') as f:
                f.write(default_css)
            print(f"Created CSS file successfully")
        except Exception as e:
            print(f"Could not create stylesheet: {e}")
    else:
        print("CSS file already exists")
    
    print("Initializing FileBrowser app...")
    try:
        app = FileBrowser()
        print("Running app...")
        app.run()
        print("App exited normally")
    except Exception as e:
        print(f"Error running file browser: {e}")
        import traceback
        traceback.print_exc()