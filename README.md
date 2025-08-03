# Constraint Manager XML Generator

A GUI application for generating Constraint-Manager XML files for Cadence Allegro 17.2.

## Features

- Multiple constraint sets support
- Enable/disable individual parameters
- Scrollable interface for many constraints
- Support for XCML (.dcfx) and XML files

## Setup

### 1. Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

### 2. Install Dependencies (if needed)

Currently, the application uses only standard library modules. If you need to add external packages:

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python constraint_form.py
```

## Usage

1. **Template File**: The default template is set to `d:\_WORK\Yariv\MEMTEK\CM_Creator\XML_example\base.dcfx`
2. **Add Constraints**: Click "+ Add Another Constraint Set" to add multiple constraint sets
3. **Enable/Disable Parameters**: Use the checkboxes next to each parameter to enable or disable them
4. **Set Values**: Enter the desired values for trace width, clearance, and impedance
5. **Generate**: Click "Generate XML" to create the output file

## File Structure

- `constraint_form.py` - Main GUI application
- `constraint_calculator.py` - XML processing logic
- `requirements.txt` - Python dependencies
- `venv/` - Virtual environment directory

## Notes

- The application supports both XCML (.dcfx) and XML files
- Multiple constraint sets are supported with unique rule names
- Disabled parameters are excluded from the generated XML
- At least one constraint set is required 