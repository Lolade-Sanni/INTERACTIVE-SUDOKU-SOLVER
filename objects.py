from customtkinter import *

def center_window(screen: CTk, width: int, height: int, scale_factor: float = 1.0):
    """Centers the window to the main display/monitor"""
    screen_width = screen.winfo_screenwidth()
    screen_height = screen.winfo_screenheight()
    x = int(((screen_width/2) - (width/2)) * scale_factor)
    y = int(((screen_height/2) - (height/1.5)) * scale_factor)
    return f"{width}x{height}+{x}+{y}"

class Cell:
    def __init__(self, parent, x, y, board):
        self.parent = parent
        self.x = x
        self.y = y
        self.board = board

        self.position = x, y
        self.available_values = self.get_available()
        self.selection_value = self.get_available()

    def get_available(self):
        numbers = {i for i  in range(1, 10)}
        spacing_dict = {0: 0, 1: 0, 2: 0,
                        3: 3, 4: 3, 5: 3,
                        6: 6, 7: 6, 8: 6}
        x = spacing_dict[self.x]
        y = spacing_dict[self.y]
        rows = self.board[self.x]
        cols = [self.board[n][self.y] for n in range(9)]
        box = self.board[x:x+3]
        box = box[0][y:y + 3] + box[1][y:y + 3] + box[2][y:y + 3]

        cell_region = set(rows + cols + box)
        intersection = list(numbers.difference(cell_region))
        intersection.sort()
        return intersection

class TimerLabel(CTkLabel):
    def __init__(self, master, running, **kwargs):
        super().__init__(master, **kwargs)
        self.running = running
        self.sec = 0
        self.mins = 0
        self.hrs = 0
        self.id = self.after(1, self.increase_time)


    def increase_time(self):
        self.sec +=1
        if self.sec == 60:
            self.mins += 1
            self.sec = 0
        if self.mins == 60:
            self.hrs += 1
            self.sec = 0
        self.configure(text=f"{self.hrs:02}:{self.mins:02}:{self.sec:02}")
        self.update()
        self.id = self.after(1000, self.increase_time)

class Label(CTkLabel):

    def __init__(self, master, i, j, **kwargs):
        super().__init__(master, **kwargs)
        self.row = i
        self.column = j
        self.position =(i, j)
        self.configure(height=28, width=28, font=("Bahnschrift", 16),text="", fg_color="grey13", corner_radius=2)

class NumEntry(CTkEntry):

    def __init__(self, master, i, j, **kwargs):
        super().__init__(master, **kwargs)
        self.row = i
        self.column = j
        self.position = (i, j)
        self.validate_command = master.register(self.validate_input)
        self.configure(height=32, width=32, font=("Bahnschrift", 16), validate="key",
                       validatecommand=(self.validate_command, "%P"))

    @staticmethod
    def validate_input(new_value):
        # Allow empty string (to enable deletion) or a single digit
        return new_value == "" or (new_value in [str(i) for i in range(1, 10)] and len(new_value) == 1)