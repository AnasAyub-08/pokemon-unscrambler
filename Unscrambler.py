import csv
from collections import defaultdict
import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
import os
import sys
from tkinter import messagebox


ctk.set_appearance_mode("Dark")  # "Dark", "Light", or "System"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"

def resource_path(relative_path):
    """ Get absolute path to resource (for PyInstaller compatibility) """
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class PokemonUnscramblerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("Pokémon Name Unscrambler")
        self.geometry("600x500")
        self.minsize(600, 500)
        try:
            icon_path = resource_path("icon.ico")
            self.iconbitmap(icon_path)
        except Exception as e:
            print(f"Failed to load icon: {e}")

        # Initialize data
        self.pokemon_data = []
        self.name_lookup = defaultdict(list)
        self.csv_path = None
        
        # Create UI
        self.create_widgets()

        # Try to load default CSV
        default_path = Path(resource_path("pokemon.csv"))
        if default_path.exists():
            self.load_csv(default_path)

    def create_widgets(self):
        """Create all GUI widgets"""
        # Configure grid layout (3 rows, 1 column)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Header frame
        self.header_frame = ctk.CTkFrame(self, corner_radius=0)
        self.header_frame.grid(row=0, column=0, sticky="nsew")
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="Pokémon Name Unscrambler",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=10)
        
        
        # Input frame
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        
        self.input_label = ctk.CTkLabel(
            self.input_frame,
            text="Enter scrambled letters:",
            font=ctk.CTkFont(weight="bold")
        )
        self.input_label.pack(anchor="w", padx=10, pady=(10, 0))
        
        self.input_entry = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="e.g. 'saurbulba' for Bulbasaur"
        )
        self.input_entry.pack(fill="x", padx=10, pady=5)
        self.input_entry.bind("<Return>", lambda e: self.unscramble())
        
        self.unscramble_button = ctk.CTkButton(
            self.input_frame,
            text="Unscramble",
            command=self.unscramble
        )
        self.unscramble_button.pack(pady=10)
        
        # Results notebook (tabs)
        self.results_notebook = ctk.CTkTabview(self)
        self.results_notebook.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Exact matches tab
        self.exact_tab = self.results_notebook.add("Exact Matches")
        self.exact_text = ctk.CTkTextbox(
            self.exact_tab,
            wrap="word",
            activate_scrollbars=True
        )
        self.exact_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Partial matches tab
        self.partial_tab = self.results_notebook.add("Partial Matches")
        self.partial_text = ctk.CTkTextbox(
            self.partial_tab,
            wrap="word",
            activate_scrollbars=True
        )
        self.partial_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = ctk.CTkLabel(
            self,
            text="Ready",
            anchor="w",
            fg_color=("gray85", "gray20"),
            corner_radius=0
        )
        self.status_bar.grid(row=4, column=0, sticky="sew")

    def browse_csv(self):
        """Open file dialog to select CSV file"""
        file_path = filedialog.askopenfilename(
            title="Select Pokémon CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            self.load_csv(Path(file_path))

    def load_csv(self, file_path):
        """Load Pokémon data from CSV file"""
        try:
            with open(file_path, mode="r", encoding="utf-8") as file:
                self.pokemon_data = list(csv.DictReader(file))
                self.create_name_lookup()
                self.csv_path = file_path
                # self.file_label.configure(text=file_path.name)
                self.update_status(f"Loaded {len(self.pokemon_data)} Pokémon")
        except Exception as e:
            self.show_error(f"Failed to load CSV file:\n{str(e)}")
            self.update_status("Error loading file")

    def create_name_lookup(self):
        """Create dictionary mapping sorted letters to Pokémon names"""
        self.name_lookup = defaultdict(list)
        for pokemon in self.pokemon_data:
            name = pokemon["name"].lower()
            # Remove hyphens and spaces for matching
            sorted_letters = "".join(sorted(name.replace("-", "").replace(" ", "")))
            self.name_lookup[sorted_letters].append(pokemon)

    def unscramble(self):
        """Find Pokémon names that match the scrambled letters"""
        scrambled = self.input_entry.get().strip()
        if not scrambled:
            self.show_warning("Please enter some letters to unscramble")
            return
            
        if not self.pokemon_data:
            self.show_warning("No Pokémon data loaded")
            return
            
        # Clean input
        scrambled = scrambled.lower().replace("-", "").replace(" ", "")
        sorted_input = "".join(sorted(scrambled))
        
        # Find exact matches (all letters used)
        exact_matches = self.name_lookup.get(sorted_input, [])
        
        # Find partial matches (some letters used)
        partial_matches = []
        for letters, pokemons in self.name_lookup.items():
            if len(letters) <= len(sorted_input) and all(letter in sorted_input for letter in letters):
                partial_matches.extend(pokemons)
        
        # Remove duplicates and exact matches from partial matches
        partial_matches = [p for p in partial_matches if p not in exact_matches]
        
        # Update UI with results
        self.update_results(exact_matches, partial_matches)
        self.update_status(f"Found {len(exact_matches)} exact and {len(partial_matches)} partial matches")

    def update_results(self, exact_matches, partial_matches):
        """Update the results text widgets"""
        # Clear previous content
        self.exact_text.configure(state="normal")
        self.exact_text.delete("1.0", "end")
        
        self.partial_text.configure(state="normal")
        self.partial_text.delete("1.0", "end")
        
        # Add exact matches
        if exact_matches:
            for pokemon in exact_matches:
                self.exact_text.insert("end", 
                    f"• {pokemon['name']} (Types: {pokemon['types']})\n")
        else:
            self.exact_text.insert("end", "No exact matches found\n")
        
        # Add partial matches
        if partial_matches:
            for pokemon in partial_matches:
                self.partial_text.insert("end", 
                    f"• {pokemon['name']} (Types: {pokemon['types']})\n")
        else:
            self.partial_text.insert("end", "No partial matches found\n")
        
        # Disable editing
        self.exact_text.configure(state="disabled")
        self.partial_text.configure(state="disabled")

    def update_status(self, message):
        """Update the status bar"""
        self.status_bar.configure(text=message)

    def show_warning(self, message):
        """Show warning message"""
        self.update_status(f"Warning: {message}")
        self.after(100, lambda: messagebox.showwarning("Warning", message))

    def show_error(self, message):
        """Show error message"""
        self.update_status(f"Error: {message}")
        self.after(100, lambda: messagebox.showerror("Error", message))

if __name__ == "__main__":
    app = PokemonUnscramblerApp()
    app.mainloop()