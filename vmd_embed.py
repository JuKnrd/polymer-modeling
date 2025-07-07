import sys
import subprocess
import re
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout
from PyQt5.QtGui import QWindow
from PyQt5.QtCore import QTimer

class VMDWrapper(QMainWindow):
    def __init__(self, files):
        super().__init__()
        self.setWindowTitle("VMD Embedded (Menu + OpenGL)")
        self.resize(1000, 900)

        self.startup_script = "startup.tcl"

        self.vmd_process = None
        self.opengl_window_id = None
        self.menu_window_id = None

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.retry_count = 0
        self.max_retries = 20

        self.launch_vmd(files)
        self.retry_timer = QTimer()
        self.retry_timer.timeout.connect(self.try_embed_vmd_windows)
        self.retry_timer.start(1000)

    def launch_vmd(self, files):
        vmd_path = "/home/julian/jupyter/vmd/vmd"
       
        if not os.path.exists(self.startup_script):
            print("Error: 'startup.tcl' not found.")
            sys.exit(1)

        args = [vmd_path, "-e", self.startup_script, "-args"] + files

        env = os.environ.copy()
        env["HOME"] = "/tmp"
        env["VMDNOUSERRC"] = "1"

        print("Launching VMD...")
        self.vmd_process = subprocess.Popen(args, env=env)

    def get_window_ids(self):
        try:
            output = subprocess.check_output(["xwininfo", "-root", "-tree"]).decode()
            opengl_match = re.search(r'(0x[0-9a-f]+)\s+"VMD .*OpenGL.*"', output)
            menu_match = re.search(r'(0x[0-9a-f]+)\s+"VMD Main"', output)

            opengl_id = int(opengl_match.group(1), 16) if opengl_match else None
            menu_id = int(menu_match.group(1), 16) if menu_match else None
            return opengl_id, menu_id
        except Exception as e:
            print(f"Error finding VMD windows: {e}")
        return None, None

    def try_embed_vmd_windows(self):
        self.retry_count += 1
        opengl_id, menu_id = self.get_window_ids()
        if opengl_id and menu_id:
            print(f"Found OpenGL: {hex(opengl_id)} | Menu: {hex(menu_id)}")
            self.opengl_window_id = opengl_id
            self.menu_window_id = menu_id
            self.embed_both_windows()
            self.retry_timer.stop()
        elif self.retry_count >= self.max_retries:
            # print("❌ Could not find all VMD windows.")
            self.retry_timer.stop()
        else:
            print("Waiting for VMD windows...")

    def embed_both_windows(self):
        # Embed main menu first (top)
        menu_qwindow = QWindow.fromWinId(self.menu_window_id)
        menu_qwindow.setVisibility(True)
        menu_container = QWidget.createWindowContainer(menu_qwindow, self)
        menu_container.setMinimumHeight(200)
        self.layout.addWidget(menu_container)

        # Embed OpenGL display below
        opengl_qwindow = QWindow.fromWinId(self.opengl_window_id)
        opengl_qwindow.setVisibility(True)
        opengl_container = QWidget.createWindowContainer(opengl_qwindow, self)
        opengl_container.setMinimumHeight(800)
        self.layout.addWidget(opengl_container)

# def launch_vmd_gui(files):
#     app = QApplication(sys.argv)
#     main_window = VMDWrapper(files)
#     main_window.show()
#     sys.exit(app.exec_())

# if __name__ == "__main__":
#     import sys
#     launch_vmd_gui(sys.argv[1:])


if __name__ == "__main__":
    import sys
    input_files = sys.argv[1:]

    app = QApplication(sys.argv)
    main_window = VMDWrapper(input_files)
    main_window.show()
    sys.exit(app.exec_())
