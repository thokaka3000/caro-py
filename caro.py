import curses
import sys

# ===================== BOARD =====================

class Board:
    EMPTY, X, O = 0, 1, 2
    WIN_COUNT = 5

    def __init__(self, size=15):
        self.size = size
        self.grid = [[self.EMPTY] * size for _ in range(size)]
        self.last_move = None

    def place(self, row, col, player):
        if self.grid[row][col] != self.EMPTY:
            return False
        self.grid[row][col] = player
        self.last_move = (row, col)
        return True

    def undo(self, row, col):
        self.grid[row][col] = self.EMPTY
        self.last_move = None

    def is_full(self):
        return all(self.grid[r][c] != self.EMPTY for r in range(self.size) for c in range(self.size))

    def check_winner(self, player):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != player:
                    continue
                for dr, dc in directions:
                    count = 1
                    cells = [(r, c)]
                    for i in range(1, self.WIN_COUNT):
                        nr, nc = r + dr * i, c + dc * i
                        if 0 <= nr < self.size and 0 <= nc < self.size and self.grid[nr][nc] == player:
                            count += 1
                            cells.append((nr, nc))
                        else:
                            break
                    if count >= self.WIN_COUNT:
                        return cells
        return None

    def get_empty_cells(self):
        cells = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == self.EMPTY:
                    cells.append((r, c))
        return cells

    def get_neighbor_cells(self, radius=2):
        filled = set()
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != self.EMPTY:
                    for dr in range(-radius, radius + 1):
                        for dc in range(-radius, radius + 1):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.size and 0 <= nc < self.size and self.grid[nr][nc] == self.EMPTY:
                                filled.add((nr, nc))
        return list(filled) if filled else [(self.size // 2, self.size // 2)]


# ===================== AI =====================

class AI:
    def __init__(self, board, player=Board.O, depth=3):
        self.board = board
        self.player = player
        self.opponent = Board.X if player == Board.O else Board.O
        self.depth = depth
        self.dirs = [(0, 1), (1, 0), (1, 1), (1, -1)]

    def best_move(self):
        moves = self.board.get_neighbor_cells(2)
        if not moves:
            return None

        best_score = float('-inf')
        best = moves[0]
        alpha = float('-inf')
        beta = float('inf')

        for r, c in moves:
            self.board.grid[r][c] = self.player
            score = self._minimax(self.depth - 1, alpha, beta, False)
            self.board.grid[r][c] = Board.EMPTY
            if score > best_score:
                best_score = score
                best = (r, c)
            alpha = max(alpha, score)
        return best

    def _minimax(self, depth, alpha, beta, is_maximizing):
        if self.board.check_winner(self.player):
            return 100000 + depth
        if self.board.check_winner(self.opponent):
            return -100000 - depth
        if depth == 0:
            return self._evaluate()

        moves = self.board.get_neighbor_cells(1)
        if not moves:
            return 0

        if is_maximizing:
            max_eval = float('-inf')
            for r, c in moves:
                self.board.grid[r][c] = self.player
                ev = self._minimax(depth - 1, alpha, beta, False)
                self.board.grid[r][c] = Board.EMPTY
                max_eval = max(max_eval, ev)
                alpha = max(alpha, ev)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for r, c in moves:
                self.board.grid[r][c] = self.opponent
                ev = self._minimax(depth - 1, alpha, beta, True)
                self.board.grid[r][c] = Board.EMPTY
                min_eval = min(min_eval, ev)
                beta = min(beta, ev)
                if beta <= alpha:
                    break
            return min_eval

    def _evaluate(self):
        score = 0
        for r in range(self.board.size):
            for c in range(self.board.size):
                if self.board.grid[r][c] == Board.EMPTY:
                    continue
                for dr, dc in self.dirs:
                    score += self._score_line(r, c, dr, dc)
        return score

    def _score_line(self, r, c, dr, dc):
        player = self.board.grid[r][c]
        sign = 1 if player == self.player else -1

        count = 0
        blocked = 0
        for i in range(5):
            nr, nc = r + dr * i, c + dc * i
            if 0 <= nr < self.board.size and 0 <= nc < self.board.size:
                if self.board.grid[nr][nc] == player:
                    count += 1
                elif self.board.grid[nr][nc] != Board.EMPTY:
                    blocked += 1
                    break
                # empty is ok
            else:
                blocked += 1
                break

        # Check if the other end is also blocked
        br, bc = r - dr, c - dc
        if not (0 <= br < self.board.size and 0 <= bc < self.board.size):
            blocked += 1
        elif self.board.grid[br][bc] != Board.EMPTY and self.board.grid[br][bc] != player:
            blocked += 1

        scores = {5: 100000, 4: 10000, 3: 1000, 2: 100, 1: 10}
        if count >= 5:
            return sign * 100000
        if count in scores:
            if blocked == 0:
                return sign * scores[count] * 2
            elif blocked == 1:
                return sign * scores[count]
            else:
                return 0
        return 0


# ===================== UI =====================

CELL_W = 4
CELL_H = 2

SYMBOLS = {Board.EMPTY: ' ', Board.X: 'X', Board.O: 'O'}


def init_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_RED, -1)      # X
    curses.init_pair(2, curses.COLOR_CYAN, -1)      # O
    curses.init_pair(3, curses.COLOR_YELLOW, -1)    # cursor
    curses.init_pair(4, curses.COLOR_GREEN, -1)     # win highlight
    curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_RED)   # X reverse
    curses.init_pair(6, curses.COLOR_WHITE, curses.COLOR_CYAN)  # O reverse
    curses.init_pair(7, curses.COLOR_BLACK, curses.COLOR_YELLOW) # cursor reverse


def board_to_screen(row, col, offset_y, offset_x):
    sy = offset_y + row * CELL_H + 1
    sx = offset_x + col * CELL_W + 2
    return sy, sx


def screen_to_board(sy, sx, offset_y, offset_x):
    row = (sy - offset_y - 1) // CELL_H
    col = (sx - offset_x - 2) // CELL_W
    return row, col


def draw_board(stdscr, board, cursor, win_cells, offset_y, offset_x):
    size = board.size
    win_set = set(win_cells) if win_cells else set()

    # Precompute cell fill strings: 4 chars per cell
    # "..." or " X " or " O "
    cell_fills = {}
    for r in range(size):
        for c in range(size):
            val = board.grid[r][c]
            is_cursor = (r == cursor[0] and c == cursor[1])
            is_win = (r, c) in win_set
            if val == Board.X:
                if is_win:
                    cell_fills[(r, c)] = (' X ', curses.color_pair(4) | curses.A_BOLD)
                elif is_cursor:
                    cell_fills[(r, c)] = (' X ', curses.color_pair(5) | curses.A_BOLD)
                else:
                    cell_fills[(r, c)] = (' X ', curses.color_pair(1) | curses.A_BOLD)
            elif val == Board.O:
                if is_win:
                    cell_fills[(r, c)] = (' O ', curses.color_pair(4) | curses.A_BOLD)
                elif is_cursor:
                    cell_fills[(r, c)] = (' O ', curses.color_pair(6) | curses.A_BOLD)
                else:
                    cell_fills[(r, c)] = (' O ', curses.color_pair(2) | curses.A_BOLD)
            else:
                if is_cursor:
                    cell_fills[(r, c)] = (' . ', curses.color_pair(7) | curses.A_BOLD)
                else:
                    cell_fills[(r, c)] = ('   ', 0)

    # Build board as list of strings, then print line by line
    total_w = size * CELL_W + 1  # 61 for 15x15
    total_h = size * CELL_H + 1  # 31 for 15x15

    for row_line in range(total_h):
        r = row_line // CELL_H       # which board row this line belongs to
        sub = row_line % CELL_H      # 0 = grid line, 1 = cell content
        screen_y = offset_y + row_line
        if screen_y >= curses.LINES:
            break

        if sub == 0:
            # Grid horizontal line: +---+---+...
            for c in range(size + 1):
                sx = offset_x + c * CELL_W
                if 0 <= sx < curses.COLS:
                    try:
                        stdscr.addch(screen_y, sx, '+')
                    except curses.error:
                        pass
                if c < size:
                    fill, _ = cell_fills.get((r, c), ('   ', 0))
                    for i in range(CELL_W - 1):
                        sx = offset_x + c * CELL_W + 1 + i
                        if 0 <= sx < curses.COLS:
                            try:
                                stdscr.addch(screen_y, sx, '-')
                            except curses.error:
                                pass
        else:
            # Cell content line: | X | O |   |...
            for c in range(size + 1):
                sx = offset_x + c * CELL_W
                if 0 <= sx < curses.COLS:
                    try:
                        stdscr.addch(screen_y, sx, '|')
                    except curses.error:
                        pass
                if c < size:
                    fill, attr = cell_fills.get((r, c), ('   ', 0))
                    for i in range(CELL_W - 1):
                        sx = offset_x + c * CELL_W + 1 + i
                        if 0 <= sx < curses.COLS:
                            try:
                                stdscr.addch(screen_y, sx, fill[i], attr)
                            except curses.error:
                                pass

    # Column numbers below board
    for c in range(size):
        sx = offset_x + c * CELL_W + 1
        y = offset_y + size * CELL_H + 1
        if 0 <= y < curses.LINES and 0 <= sx < curses.COLS - 1:
            num = f'{c:2d}'
            try:
                stdscr.addstr(y, sx, num, curses.A_DIM)
            except curses.error:
                pass

    # Row numbers left of board
    for r in range(size):
        sy = offset_y + r * CELL_H + 1
        x = offset_x - 3
        if 0 <= sy < curses.LINES and 0 <= x < curses.COLS - 1:
            num = f'{r:2d}'
            try:
                stdscr.addstr(sy, x, num, curses.A_DIM)
            except curses.error:
                pass


def draw_status(stdscr, board, current_player, mode, message, offset_y):
    size = board.size
    y = offset_y + size * CELL_H + 3

    if y >= curses.LINES:
        return

    if message:
        try:
            stdscr.addstr(y, 2, message, curses.A_BOLD | curses.A_REVERSE)
        except curses.error:
            pass
    else:
        name = 'X' if current_player == Board.X else 'O'
        mode_str = 'PvP' if mode == 1 else 'PvAI'
        attr = curses.color_pair(1) if current_player == Board.X else curses.color_pair(2)
        try:
            stdscr.addstr(y, 2, f'  Mode: {mode_str}  |  ')
            stdscr.addstr(f'Lượt của: {name}', attr | curses.A_BOLD)
            stdscr.addstr(f'  |  ↑↓←→/WASD: Di chuyển  |  Enter/Space: Đặt  |  Click: Đặt  |  Q: Thoát')
        except curses.error:
            pass


def draw_menu(stdscr):
    stdscr.clear()
    h, w = stdscr.getmaxyx()

    menu = [
        '',
        '  ██████╗ █████╗ ██████╗  ██████╗  ',
        ' ██╔════╝██╔══██╗██╔══██╗██╔═══██╗ ',
        ' ██║     ███████║██████╔╝██║   ██║ ',
        ' ██║     ██╔══██║██╔══██╗██║   ██║ ',
        ' ╚██████╗██║  ██║██║  ██║╚██████╔╝ ',
        '  ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝  ',
        '',
        '       ╔══════════════════════╗',
        '       ║                      ║',
        '       ║  1. Người vs Người   ║',
        '       ║  2. Người vs Máy     ║',
        '       ║                      ║',
        '       ║  Q. Thoát            ║',
        '       ║                      ║',
        '       ╚══════════════════════╝',
        '',
        '       Nhấn phím để chọn...',
    ]

    start_y = max(0, (h - len(menu)) // 2)
    for i, line in enumerate(menu):
        x = max(0, (w - len(line)) // 2)
        if start_y + i < h:
            try:
                stdscr.addstr(start_y + i, x, line, curses.color_pair(1) | curses.A_BOLD)
            except curses.error:
                pass

    stdscr.refresh()

    while True:
        key = stdscr.getch()
        if key == ord('1'):
            return 1
        if key == ord('2'):
            return 2
        if key in (ord('q'), ord('Q')):
            return None


def draw_game_over(stdscr, winner, offset_y, size):
    y = offset_y + size * CELL_H + 5
    if y >= curses.LINES:
        y = curses.LINES - 3

    if winner == 0:
        msg = '  HÒA! Bàn cờ đã đầy.  '
    else:
        name = 'X' if winner == Board.X else 'O'
        msg = f'  {name} THẮNG! Chúc mừng!  '

    w = curses.COLS
    x = max(0, (w - len(msg)) // 2)

    try:
        stdscr.addstr(y, x, msg, curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(y + 1, max(0, (w - 30) // 2), '  Nhấn R để chơi lại | Q để thoát  ')
    except curses.error:
        pass


# ===================== MAIN =====================

def main(stdscr):
    curses.curs_set(0)
    stdscr.keypad(True)
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)
    init_colors()

    while True:
        mode = draw_menu(stdscr)
        if mode is None:
            return

        board = Board(15)
        ai = AI(board, Board.O, depth=3) if mode == 2 else None
        current_player = Board.X
        cursor = [board.size // 2, board.size // 2]
        win_cells = None
        game_over = False
        message = ''

        offset_x = max(5, (curses.COLS - board.size * CELL_W - 1) // 2)
        offset_y = max(1, (curses.LINES - board.size * CELL_H - 8) // 2)

        while True:
            stdscr.clear()
            if win_cells is None and not game_over:
                win_x = board.check_winner(Board.X)
                win_o = board.check_winner(Board.O)
                if win_x:
                    win_cells = win_x
                    game_over = True
                    message = 'X THẮNG!'
                elif win_o:
                    win_cells = win_o
                    game_over = True
                    message = 'O THẮNG!'
                elif board.is_full():
                    game_over = True
                    message = 'HÒA! Bàn cờ đầy.'

            draw_board(stdscr, board, cursor, win_cells, offset_y, offset_x)
            draw_status(stdscr, board, current_player, mode, message, offset_y)

            if game_over:
                winner = Board.X if win_cells and board.grid[win_cells[0][0]][win_cells[0][1]] == Board.X else (
                    Board.O if win_cells else 0)
                draw_game_over(stdscr, winner, offset_y, board.size)

            stdscr.refresh()

            if game_over:
                key = stdscr.getch()
                if key in (ord('r'), ord('R')):
                    break
                if key in (ord('q'), ord('Q')):
                    return
                continue

            # AI turn
            if mode == 2 and current_player == Board.O:
                stdscr.addstr(curses.LINES - 1, 2, '  AI đang suy nghĩ...', curses.A_DIM)
                stdscr.refresh()
                assert ai is not None
                move = ai.best_move()
                if move:
                    board.place(move[0], move[1], current_player)
                    cursor[0], cursor[1] = move[0], move[1]
                current_player = Board.X
                continue

            # Human input
            key = stdscr.getch()

            if key in (ord('q'), ord('Q')):
                return

            if key in (curses.KEY_UP, ord('w'), ord('W')):
                cursor[0] = max(0, cursor[0] - 1)
            elif key in (curses.KEY_DOWN, ord('s'), ord('S')):
                cursor[0] = min(board.size - 1, cursor[0] + 1)
            elif key in (curses.KEY_LEFT, ord('a'), ord('A')):
                cursor[1] = max(0, cursor[1] - 1)
            elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
                cursor[1] = min(board.size - 1, cursor[1] + 1)
            elif key in (ord(' '), 32, ord('\n'), curses.KEY_ENTER, 10, 13):
                if board.place(cursor[0], cursor[1], current_player):
                    current_player = Board.O if current_player == Board.X else Board.X
            elif key == curses.KEY_MOUSE:
                try:
                    _, mx, my, _, bstate = curses.getmouse()
                    if bstate & curses.BUTTON1_CLICKED:
                        row, col = screen_to_board(my, mx, offset_y, offset_x)
                        if 0 <= row < board.size and 0 <= col < board.size:
                            cursor[0], cursor[1] = row, col
                            if board.place(row, col, current_player):
                                current_player = Board.O if current_player == Board.X else Board.X
                except curses.error:
                    pass


if __name__ == '__main__':
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
