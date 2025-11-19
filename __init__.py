import tkinter as tk
from app.ui import PostmanUI

def main():
    root = tk.Tk()
    app = PostmanUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
