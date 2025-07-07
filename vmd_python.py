
import sys
import subprocess
import time
import re
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout
from PyQt5.QtGui import QWindow
from PyQt5.QtCore import QTimer

class VMDWrapper(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VMD Embedded in PyQt5 (Linux/X11 Hack)")
        self.resize(900, 700)

        self.vmd_process = None
        self.vmd_window_id = None

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.retry_count = 0
        self.max_retries = 15

        self.launch_vmd()
        self.retry_timer = QTimer()
        self.retry_timer.timeout.connect(self.try_embed_vmd)
        self.retry_timer.start(1000)  # every second

    def launch_vmd(self):
        if not os.path.exists("startup.tcl"):
            print("Error: 'startup.tcl' not found.")
            sys.exit(1)

        print("Launching VMD with startup script...")
        self.vmd_process = subprocess.Popen(["/home/julian/jupyter/vmd/vmd", "-e", "startup.tcl"])

    def get_vmd_opengl_window_id(self):
        try:
            output = subprocess.check_output(["xwininfo", "-root", "-tree"]).decode()
            match = re.search(r'(?P<id>0x[0-9a-f]+)\s+"VMD.*OpenGL.*"', output)
            if match:
                return int(match.group("id"), 16)
        except Exception as e:
            print(f"Error finding VMD window: {e}")
        return None

    def try_embed_vmd(self):
        self.retry_count += 1
        win_id = self.get_vmd_opengl_window_id()
        if win_id:
            print(f"✅ Found VMD OpenGL window: {hex(win_id)}")
            self.vmd_window_id = win_id
            self.embed_window()
            self.retry_timer.stop()
        elif self.retry_count >= self.max_retries:
            print("❌ Failed to find VMD OpenGL window after several attempts.")
            self.retry_timer.stop()
        else:
            print("Waiting for VMD window...")

    def embed_window(self):
        vmd_qwindow = QWindow.fromWinId(self.vmd_window_id)
        vmd_qwindow.setVisibility(True)
        vmd_qwindow.requestUpdate()
        vmd_qwindow.resize(800, 600)

        container = QWidget.createWindowContainer(vmd_qwindow, self)
        container.setMinimumSize(800, 600)
        container.update()
        self.layout.addWidget(container)
        print("✅ VMD window embedded successfully.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VMDWrapper()
    window.show()
    sys.exit(app.exec_())
