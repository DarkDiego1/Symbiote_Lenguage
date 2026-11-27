import tkinter as tk

from gui import Gui
from splash import Splash


def main():
    root = tk.Tk()
    root.withdraw()

    def abrir():
        root.deiconify()
        Gui(root)

    Splash(root).mostrar(2200, abrir)
    root.mainloop()


if __name__ == "__main__":
    main()