from objects import *

set_default_color_theme("green")

class SudokuSolver(CTk):
    font = ("Bahnschrift", 18)
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title("SUDOKU SOLVER")
        self.geometry(center_window(self, 500, 550, self._get_window_scaling()))
        self.resizable(False, False)
        self.iconbitmap("s0urcec0de.ico")

        self.title = CTkLabel(self, text="SUDOKU SOLVER",
                              height=50,
                              fg_color=('#2CC985', '#2FA572'),
                              font=self.font,
                              corner_radius=5)

        self.board_frame = CTkFrame(self, width=252, height=252)
        self.solve_btn = CTkButton(self,width=200, height=75, text="SOLVE", font=self.font, command=self.solve)

        self.fill()
        self.solving = False
        self.board = []

        self.bind("<Key>",self.toggle)
        self.bind("<Return>", lambda event: self.solve)
        self.mainloop()

    def toggle(self, event):
        active_widget = self.board_frame.focus_displayof()
        for widgets in self.board_frame.winfo_children():
            for inner_widget in widgets.winfo_children():
                if inner_widget == active_widget:
                    active_index = self.board_frame.winfo_children().index(widgets)
                    direction_dict = {"Up":(active_index > 8, -9),
                                      "Down": (active_index < 72, +9),
                                      "Left":(active_index > 0, -1),
                                      "Right":(active_index < 80, 1)}
                    try:
                        limit, shift = direction_dict[event.keysym]
                        if limit:
                            active_widget = self.board_frame.winfo_children()[active_index + shift]
                            active_widget.focus()
                    except KeyError:
                        pass

    def new(self):
        for widgets in self.board_frame.winfo_children():
            widgets.destroy()
        for widget in self.winfo_children():
            widget.pack_forget()
        self.fill()

    def fill(self):
        self.title.pack(fill=X, padx=10, pady=10)
        self.board_frame.pack(padx=10, pady=10)
        self.board_frame.rowconfigure(9)
        self.board_frame.columnconfigure(9)
        for i in range(9):
            for j in range(9):
                e = NumEntry(self.board_frame, i, j, justify=CENTER, )
                e.grid(row=i, column=j, sticky=NSEW)
        self.solve_btn.pack(expand=1, padx=5, pady=10)


    def is_valid_board(self):
        # Checks rows and columns
        for i in range(9):
            board_row = self.board[i]
            board_column = [self.board[n][i] for n in range(9)]
            for num in range(1, 10):
                if board_row.count(num) > 1 or board_column.count(num) > 1:
                    return False
            # Checks boxes
            if i in [0, 3, 6]:
                for n in range(0, 9, 3):
                    box = self.board[i:i + 3]
                    box = box[0][n:n + 3] + box[1][n:n + 3] + box[2][n:n + 3]
                    for num in range(1, 10):
                        if box.count(num) > 1:
                            return False
        return True

    def retain_board(self):

        for i in range(9):
            for j in range(9):
                if self.board[i][j]:
                    self.update_label(i, j, self.board[i][j])

    def convert_board(self):
        board = []
        for i in range(9):
            row = [widgets.get() for widgets in self.board_frame.winfo_children()[9*i:9*(i+1)]]
            for index, value in enumerate(row):
                try:
                    row[index] = int(value)
                except ValueError:
                    row[index] = 0
            board.append(row)
        self.board = board

    def update_label(self, i, j, value):
        for widget in self.board_frame.winfo_children():
            if widget.position == (i, j):
                widget.configure(text=value)
        self.update()

    def is_solved(self):
        for i in range(9):
            for j in range(9):
                if not self.board[i][j]:
                    break
        else:
            no_zeros = True
        if self.is_valid_board() and no_zeros:
            return True
        return False

    def assign_cells(self):
        cell_list = []
        first_cell = True
        for i in range(9):
            for j in range(9):
                if not self.board[i][j]:
                    if first_cell:
                        cell_list.append(Cell(None, i, j, self.board))
                    else:
                        cell_list.append(Cell(cell_list[-1], i, j, self.board))

        cell_list = sorted(cell_list, key=lambda c: len(c.available_values))
        return cell_list

    def order_lcv(self, cell):
        value_constraints = []

        for value in cell.available_values:
            constraint_count = 0

            for i in range(9):
                # row
                if self.board[cell.x][i] == 0:
                    if value in Cell(None, cell.x, i, self.board).available_values:
                        constraint_count += 1

                # column
                if self.board[i][cell.y] == 0:
                    if value in Cell(None, i, cell.y, self.board).available_values:
                        constraint_count += 1

            # box
            box_x = (cell.x // 3) * 3
            box_y = (cell.y // 3) * 3

            for i in range(box_x, box_x + 3):
                for j in range(box_y, box_y + 3):
                    if self.board[i][j] == 0:
                        if value in Cell(None, i, j, self.board).available_values:
                            constraint_count += 1

            value_constraints.append((value, constraint_count))

        value_constraints.sort(key=lambda x: x[1])

        return [v[0] for v in value_constraints]

    def solve(self):
        def backtrack():
            selection_cell_list = self.assign_cells()
            if not selection_cell_list:
                return self.is_solved()

            cell = selection_cell_list[0]
            cell.selection_value = self.order_lcv(cell)
            while cell.selection_value:
                value = cell.selection_value[0]
                self.board[cell.x][cell.y] = value
                self.update_label(cell.x, cell.y, value)

                if self.is_valid_board():
                    selection_cell_list.remove(cell)
                    if backtrack():
                        return True

                    selection_cell_list.insert(0, cell)

                self.board[cell.x][cell.y] = 0
                cell.selection_value.remove(value)
            return False

        self.solving = True
        self.convert_board()

        for widgets in self.board_frame.winfo_children():
            widgets.destroy()
        self.solve_btn.pack_forget()

        timer = TimerLabel(self,
                           self.solving,
                           text="", height=50,
                           fg_color=('#2CC985', '#2FA572'),
                           font=self.font,
                           corner_radius=5)
        
        timer.pack(side=TOP, fill=X, padx=10)

        for i in range(9):
            for j in range(9):
                l = Label(self.board_frame, i, j , justify=CENTER,)
                l.grid(row=i, column=j, sticky=NSEW, padx=1, pady=1)

        frame = CTkFrame(self)
        frame.pack(side=BOTTOM, fill=BOTH, expand=1,  padx=10, pady=10)
        self.retain_board()
        buttonframe = CTkFrame(frame)

        buttonframe.pack(side=TOP, fill=BOTH, expand=1, padx=10, pady=5)
        label = CTkLabel(frame, font=self.font, wraplength=150, fg_color=('#2CC985', '#2FA572'), corner_radius=5)

        reset_btn = CTkButton(buttonframe, text="RESET", command=self.new)
        reset_btn.pack(fill=BOTH, expand=1)

        new_btn = CTkButton(buttonframe, text="NEW ?", command=self.new)
        cancel_btn = CTkButton(buttonframe, text="CANCEL", command=self.quit)
        if backtrack(): #resolve
            timer.after_cancel(timer.id)
            label.configure(text="SOLVED")
        else:
            timer.after_cancel(timer.id)
            label.configure(text="NO SOLUTION EXISTS")

        reset_btn.destroy()
        label.pack(side=TOP, fill=BOTH, expand=1, padx=10, pady=5)
        new_btn.pack(side=LEFT, fill=BOTH, expand=1)
        cancel_btn.pack(side=LEFT, fill=BOTH, expand=1)

SudokuSolver()

