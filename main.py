import sys
from PyQt5.QtWidgets import QApplication
from scanner_gui import ScannerMainWindow

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper

def main():
    app = QApplication(sys.argv)
    
    # Optional: Set a style or palette here for "Premium Design"
    app.setStyle("Fusion")
    
    window = ScannerMainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
