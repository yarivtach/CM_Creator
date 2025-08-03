#!/usr/bin/env python3
"""
GUI for building Constraint-Manager XML for Cadence Allegro 17.2
@author: Yariv
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from constraint_calculator import update_constraint_xml


class ConstraintSet:
    """Represents a single constraint set with its parameters and enable states."""
    def __init__(self, parent_frame, row, on_remove=None):
        self.frame = ttk.Frame(parent_frame)
        self.frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(5, 0))
        
        # Enable/disable checkboxes for each parameter
        self.trace_width_enabled = tk.BooleanVar(value=True)
        self.clearance_enabled = tk.BooleanVar(value=True)
        self.impedance_enabled = tk.BooleanVar(value=True)
        
        # Parameter values
        self.trace_width = tk.DoubleVar(value=6.0)
        self.clearance = tk.DoubleVar(value=6.0)
        self.impedance = tk.DoubleVar(value=50.0)
        
        # Create the constraint set UI
        self._create_ui(on_remove)
    
    def _create_ui(self, on_remove):
        # Header with remove button
        header_frame = ttk.Frame(self.frame)
        header_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 5))
        
        ttk.Label(header_frame, text="Constraint Set", font=("Segoe UI Semibold", 10)).pack(side="left")
        if on_remove:
            ttk.Button(header_frame, text="Remove", command=on_remove, 
                      style="Danger.TButton").pack(side="right")
        
        # Parameter rows
        row = 1
        
        # Trace width
        ttk.Label(self.frame, text="Default trace width (mil):").grid(row=row, column=0, sticky="w")
        self.trace_width_entry = ttk.Entry(self.frame, textvariable=self.trace_width, state="normal")
        self.trace_width_entry.grid(row=row, column=1, sticky="ew")
        ttk.Checkbutton(self.frame, text="Enable", variable=self.trace_width_enabled).grid(row=row, column=2, padx=(5, 0))
        
        row += 1
        # Clearance
        ttk.Label(self.frame, text="Clearance (mil):").grid(row=row, column=0, sticky="w")
        self.clearance_entry = ttk.Entry(self.frame, textvariable=self.clearance, state="normal")
        self.clearance_entry.grid(row=row, column=1, sticky="ew")
        ttk.Checkbutton(self.frame, text="Enable", variable=self.clearance_enabled).grid(row=row, column=2, padx=(5, 0))
        
        row += 1
        # Impedance
        ttk.Label(self.frame, text="Target impedance (Ω):").grid(row=row, column=0, sticky="w")
        self.impedance_entry = ttk.Entry(self.frame, textvariable=self.impedance, state="normal")
        self.impedance_entry.grid(row=row, column=1, sticky="ew")
        ttk.Checkbutton(self.frame, text="Enable", variable=self.impedance_enabled).grid(row=row, column=2, padx=(5, 0))
        
        # Configure grid weights
        self.frame.columnconfigure(1, weight=1)
        
        # Bind checkbox events to update entry states
        self.trace_width_enabled.trace("w", self._update_entry_states)
        self.clearance_enabled.trace("w", self._update_entry_states)
        self.impedance_enabled.trace("w", self._update_entry_states)
        
        # Initial state update
        self._update_entry_states()
    
    def _update_entry_states(self, *args):
        """Update entry states based on checkbox values."""
        self.trace_width_entry.config(state="normal" if self.trace_width_enabled.get() else "disabled")
        self.clearance_entry.config(state="normal" if self.clearance_enabled.get() else "disabled")
        self.impedance_entry.config(state="normal" if self.impedance_enabled.get() else "disabled")
    
    def get_parameters(self):
        """Return a dictionary of enabled parameters."""
        params = {}
        if self.trace_width_enabled.get():
            params["trace_width"] = self.trace_width.get()
        if self.clearance_enabled.get():
            params["clearance"] = self.clearance.get()
        if self.impedance_enabled.get():
            params["impedance"] = self.impedance.get()
        return params


class ConstraintForm(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Allegro Constraint-XML Generator")
        self.geometry("600x500")
        self.resizable(True, True)

        # ===  STYLE  =======================================================
        ttk.Style().configure("TLabel", font=("Segoe UI", 10))
        ttk.Style().configure("TEntry", font=("Segoe UI", 10))
        ttk.Style().configure("TButton", font=("Segoe UI Semibold", 10))
        ttk.Style().configure("Danger.TButton", foreground="red")

        # Create main scrollable frame
        self.canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        # Pack scrollable elements
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mouse wheel to scroll
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        main = ttk.Frame(self.scrollable_frame, padding=20)
        main.pack(fill="both", expand=True)

        # --- Template XML --------------------------------------------------
        ttk.Label(main, text="XML template (base):").grid(row=0, column=0, sticky="w")
        self.template_path = tk.StringVar(value=r"d:\_WORK\Yariv\MEMTEK\CM_Creator\XML_example\base.dcfx")
        ttk.Entry(main, textvariable=self.template_path, width=40).grid(row=0, column=1, padx=5)
        ttk.Button(main, text="Browse…", command=self._browse_template).grid(row=0, column=2)

        # --- Constraints container ------------------------------------------
        self.constraints_frame = ttk.LabelFrame(main, text="Design Constraints")
        self.constraints_frame.grid(row=1, column=0, columnspan=3, pady=15, sticky="ew")
        
        # Store constraint sets
        self.constraint_sets = []
        
        # Add first constraint set
        self._add_constraint_set()

        # --- Add constraint button ------------------------------------------
        ttk.Button(main, text="+ Add Another Constraint Set", 
                  command=self._add_constraint_set).grid(row=2, column=0, columnspan=3, pady=10)

        # --- Output directory ---------------------------------------------
        ttk.Label(main, text="Output directory:").grid(row=3, column=0, sticky="w", pady=(10, 0))
        self.out_dir = tk.StringVar()
        ttk.Entry(main, textvariable=self.out_dir, width=40).grid(row=3, column=1, padx=5, pady=(10, 0))
        ttk.Button(main, text="Browse…", command=self._browse_output).grid(row=3, column=2, pady=(10, 0))

        # --- Generate button ----------------------------------------------
        ttk.Button(main, text="Generate XML", command=self._generate,
                   style="Accent.TButton").grid(row=4, column=0, columnspan=3,
                                                pady=20, ipadx=10)

        # Make columns auto-expanding
        main.columnconfigure(1, weight=1)

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling."""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _add_constraint_set(self):
        """Add a new constraint set to the form."""
        def remove_this_set():
            self._remove_constraint_set(constraint_set)
        
        constraint_set = ConstraintSet(self.constraints_frame, len(self.constraint_sets), remove_this_set)
        self.constraint_sets.append(constraint_set)
    
    def _remove_constraint_set(self, constraint_set):
        """Remove a constraint set from the form."""
        if len(self.constraint_sets) > 1:  # Keep at least one constraint set
            self.constraint_sets.remove(constraint_set)
            constraint_set.frame.destroy()
            # Repack remaining constraint sets
            for i, cs in enumerate(self.constraint_sets):
                cs.frame.grid(row=i, column=0, columnspan=3, sticky="ew", pady=(5, 0))
        else:
            messagebox.showwarning("Warning", "At least one constraint set is required.")

    # =========================  callbacks  ================================
    def _browse_template(self):
        path = filedialog.askopenfilename(title="Choose base XCML file",
                                          filetypes=[("XCML files", "*.dcfx"), ("XML files", "*.xml"), ("All files", "*.*")])
        if path:
            self.template_path.set(path)

    def _browse_output(self):
        directory = filedialog.askdirectory(title="Save to directory")
        if directory:
            self.out_dir.set(directory)

    def _generate(self):
        tmpl = Path(self.template_path.get())
        outd = Path(self.out_dir.get())

        if not tmpl.is_file():
            messagebox.showerror("Error", "Template XML not found.")
            return
        if not outd.exists():
            messagebox.showerror("Error", "Output directory is invalid.")
            return

        # Collect all enabled parameters from all constraint sets
        all_params = {}
        for i, constraint_set in enumerate(self.constraint_sets):
            params = constraint_set.get_parameters()
            if params:  # Only include sets with enabled parameters
                # Add set index to parameter names to avoid conflicts
                for key, value in params.items():
                    all_params[f"{key}_set_{i+1}"] = value

        if not all_params:
            messagebox.showerror("Error", "No parameters are enabled. Please enable at least one parameter.")
            return

        dst = outd / f"{tmpl.stem}_updated.xml"

        try:
            update_constraint_xml(tmpl, dst, **all_params)
            messagebox.showinfo("Success", f"XML saved to:\n{dst}")
        except Exception as exc:
            messagebox.showerror("Generation failed", str(exc))


if __name__ == "__main__":
    app = ConstraintForm()
    app.mainloop()
