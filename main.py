"""Звёздный курьер — точка входа. Запуск: python main.py"""
import os
import tkinter as tk

import settings as S
from game import Game, IMG_DIR


def main():
    root = tk.Tk()
    root.title(S.TITLE)
    root.resizable(False, False)
    try:
        root.iconphoto(True, tk.PhotoImage(file=os.path.join(IMG_DIR, "icon.png")))
    except tk.TclError:
        pass
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
