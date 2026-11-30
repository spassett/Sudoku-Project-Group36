import math
import random

class SudokuGenerator:
    def __init__(self, row_length, removed_cells):
        self.row_length = row_length
        self.removed_cells = removed_cells
        self.box_length = int(math.sqrt(row_length))
        self.board = [[0 for _ in range(row_length)] for _ in range(row_length)]

    def get_board(self): # returns a 2D list, which represents the board
        return self.board

    def print_board(self): # displays the board to the console
        for row in self.board:
            print(" ".join(str(num) for num in row))

    def valid_in_row(self, row, num): # determines if num is valid in a given row of the board
        return num not in self.board[row]

    def valid_in_col(self, col, num): # determines if num is valid in a given column of the board
        for row in range(self.row_length):
            if self.board[row][col] == num:
                return False
        return True

    def valid_in_box(self, row_start, col_start, num): # determines if num is valid in the 3x3 box
        # from (row_start, col_start) to (row_start + 2, col_start + 2)
        for r in range(row_start, row_start + self.box_length):
            for c in range(col_start, col_start + self.box_length):
                if self.board[r][c] == num:
                    return False
        return True

    def is_valid(self, row, col, num): # determines if it's valid to enter num at (row, col)
        row_start = (row // self.box_length) * self.box_length
        col_start = (col // self.box_length) * self.box_length
        return (
            self.valid_in_row(row, num)
            and self.valid_in_col(col, num)
            and self.valid_in_box(row_start, col_start, num)
        )

    def fill_box(self, row_start, col_start): # randomly fills in values in the 3x3 box from
        # (row_start, col_start) to (row_start + 2, col_start + 2)
        nums = list(range(1, self.row_length + 1))
        random.shuffle(nums)
        idx = 0
        for r in range(row_start, row_start + self.box_length):
            for c in range(col_start, col_start + self.box_length):
                self.board[r][c] = nums[idx]
                idx += 1

    def fill_diagonal(self): # fills the 3 boxes along the main diagonal of the board
        for i in range(0, self.row_length, self.box_length):
            self.fill_box(i, i)

    def fill_remaining(self, row, col): # fills the remaining squares in the board
        if col >= self.row_length and row < self.row_length - 1:
            row += 1
            col = 0
        if row >= self.row_length and col >= self.row_length:
            return True
        if row < self.box_length:
            if col < self.box_length:
                col = self.box_length
        elif row < self.row_length - self.box_length:
            if col == int(row // self.box_length) * self.box_length:
                col += self.box_length
        else:
            if col == self.row_length - self.box_length:
                row += 1
                col = 0
                if row >= self.row_length:
                    return True

        for num in range(1, self.row_length + 1):
            if self.is_valid(row, col, num):
                self.board[row][col] = num
                if self.fill_remaining(row, col + 1):
                    return True
                self.board[row][col] = 0
        return False

    def fill_values(self): # constructs a solution
        self.fill_diagonal()
        self.fill_remaining(0, self.box_length)

    def remove_cells(self): # removes the appropriate number of cells from the board
        removed = 0
        while removed < self.removed_cells:
            row = random.randint(0, self.row_length - 1)
            col = random.randint(0, self.row_length - 1)
            if self.board[row][col] != 0:
                self.board[row][col] = 0
                removed += 1

def generate_sudoku(size, removed):
    sudoku = SudokuGenerator(size, removed)
    sudoku.fill_values()
    sudoku.remove_cells()
    return sudoku.get_board()