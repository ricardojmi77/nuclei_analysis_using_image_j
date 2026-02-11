import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import cv2
import gc

# --- Configuration ---
SOURCE_DIR = "data/raw_data"
TARGET_FOLDERS = {
    '1': "data/noisy_images",
    '2': "data/white_spots",
    'auto': "data/corrupted_images" 
}

for folder in TARGET_FOLDERS.values():
    os.makedirs(folder, exist_ok=True)

class ScientificImageSorter:
    def __init__(self, source_dir):
        self.source_dir = source_dir
        self.files = sorted([f for f in os.listdir(source_dir) 
                            if f.lower().endswith(('.tif', '.tiff'))])
        self.index = 0
        
        if not self.files:
            print(f"No .tif images found in {source_dir}!")
            return

        # Large figure setup
        self.fig, self.ax = plt.subplots(figsize=(16, 10))
        self.fig.canvas.manager.set_window_title('TIF Data Cleaning Tool')
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        
        self.show_image()
        plt.show()

    def show_image(self):
        success = False
        
        while not success and self.files:
            if self.index >= len(self.files):
                self.index = 0

            file_name = self.files[self.index]
            file_path = os.path.join(self.source_dir, file_name)
            
            # Load with OpenCV for stability
            data = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

            if data is not None:
                self.ax.clear()
                self.fig.texts.clear() # Clear old legend text

                # Display image
                self.ax.imshow(data, cmap='gray')
                self.ax.set_title(f"FILE: {file_name}", fontsize=14, fontweight='bold', pad=15)
                self.ax.axis('off')

                # Sidebar Legend (Positioned to the right)
                legend_text = (
                    f"PROGRESS\n{self.index + 1} / {len(self.files)}\n\n"
                    "CONTROLS\n"
                    "───────────────────\n"
                    "[1] -> NOISY_IMAGES\n"
                    "[2] -> WHITE_SPOTS\n\n"
                    "[Right] -> Skip Next\n"
                    "[Left]  -> Previous\n\n"
                    "[Esc]   -> Quit\n"
                    "───────────────────\n"
                    "Corrupted files are\n"
                    "moved automatically."
                )
                
                # Add text to the right side of the figure
                self.fig.text(0.82, 0.5, legend_text, fontsize=12, va='center', 
                             family='monospace', linespacing=1.8,
                             bbox=dict(facecolor='#f0f0f0', alpha=0.9, edgecolor='black', boxstyle='round,pad=1'))

                # Adjust subplot to leave 20% width on the right for the legend
                plt.subplots_adjust(left=0.05, right=0.80, top=0.9, bottom=0.05)
                
                self.fig.canvas.draw()
                success = True
            else:
                print(f"[!] AUTO-HANDLING CORRUPTED: {file_name}")
                self.move_to_corrupted(file_name)
                gc.collect()

        if not self.files:
            self.ax.clear()
            self.fig.texts.clear()
            self.ax.text(0.5, 0.5, "ALL IMAGES PROCESSED", ha='center', va='center', fontsize=20, color='green')
            self.ax.axis('off')
            self.fig.canvas.draw()

    def move_to_corrupted(self, filename):
        src = os.path.join(self.source_dir, filename)
        dst = os.path.join(TARGET_FOLDERS['auto'], filename)
        try:
            shutil.move(src, dst)
            if filename in self.files:
                self.files.remove(filename)
            if self.index >= len(self.files) and self.files:
                self.index = len(self.files) - 1
        except Exception as e:
            print(f"Error moving corrupted file: {e}")

    def move_file(self, folder_key):
        if not self.files: return
        target_dir = TARGET_FOLDERS[folder_key]
        filename = self.files[self.index]
        src = os.path.join(self.source_dir, filename)
        dst = os.path.join(target_dir, filename)
        
        try:
            shutil.move(src, dst)
            print(f"Moved: {filename} -> {target_dir}")
            self.files.pop(self.index)
            if self.index >= len(self.files) and self.files:
                self.index = len(self.files) - 1
            self.show_image()
        except Exception as e:
            print(f"Move error: {e}")

    def on_key(self, event):
        if not self.files: return
        if event.key == 'right':
            self.index = (self.index + 1) % len(self.files)
            self.show_image()
        elif event.key == 'left':
            self.index = (self.index - 1) % len(self.files)
            self.show_image()
        elif event.key in ['1', '2']:
            self.move_file(event.key)
        elif event.key == 'escape':
            plt.close()

if __name__ == "__main__":
    ScientificImageSorter(SOURCE_DIR)