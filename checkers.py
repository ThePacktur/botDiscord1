from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple


Position = Tuple[int, int]


@dataclass
class MoveResult:
    ok: bool
    message: str
    captured: bool = False
    winner: Optional[int] = None


class CheckersGame:
    """Motor sencillo de damas para 2 jugadores.

    - player 1 usa piezas negras ("b" / "B")
    - player 2 usa piezas rojas ("r" / "R")
    """

    EMPTY = "."

    def __init__(self, player1_id: int, player2_id: int) -> None:
        self.player1_id = player1_id
        self.player2_id = player2_id
        self.current_player = 1
        self.board: List[List[str]] = [[self.EMPTY for _ in range(8)] for _ in range(8)]
        self._setup_board()

    def _setup_board(self) -> None:
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.board[row][col] = "r"

        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.board[row][col] = "b"

    @staticmethod
    def parse_square(square: str) -> Optional[Position]:
        square = square.strip().upper()
        if len(square) != 2:
            return None

        col_char, row_char = square[0], square[1]
        if col_char < "A" or col_char > "H" or row_char < "1" or row_char > "8":
            return None

        col = ord(col_char) - ord("A")
        row = 8 - int(row_char)
        return row, col

    @staticmethod
    def square_name(pos: Position) -> str:
        row, col = pos
        return f"{chr(ord('A') + col)}{8 - row}"

    def _belongs_to_current_player(self, piece: str) -> bool:
        if self.current_player == 1:
            return piece in {"b", "B"}
        return piece in {"r", "R"}

    def _is_opponent_piece(self, piece: str) -> bool:
        if self.current_player == 1:
            return piece in {"r", "R"}
        return piece in {"b", "B"}

    def _move_dirs(self, piece: str) -> List[Tuple[int, int]]:
        if piece == "b":
            return [(-1, -1), (-1, 1)]
        if piece == "r":
            return [(1, -1), (1, 1)]
        return [(-1, -1), (-1, 1), (1, -1), (1, 1)]

    def _inside(self, pos: Position) -> bool:
        r, c = pos
        return 0 <= r < 8 and 0 <= c < 8

    def move(self, from_pos: Position, to_pos: Position, player_id: int) -> MoveResult:
        if self.current_player == 1 and player_id != self.player1_id:
            return MoveResult(False, "No es tu turno.")
        if self.current_player == 2 and player_id != self.player2_id:
            return MoveResult(False, "No es tu turno.")

        if not (self._inside(from_pos) and self._inside(to_pos)):
            return MoveResult(False, "Movimiento fuera del tablero.")

        fr, fc = from_pos
        tr, tc = to_pos
        piece = self.board[fr][fc]

        if piece == self.EMPTY:
            return MoveResult(False, "No hay pieza en la casilla inicial.")
        if not self._belongs_to_current_player(piece):
            return MoveResult(False, "Esa pieza no te pertenece.")
        if self.board[tr][tc] != self.EMPTY:
            return MoveResult(False, "La casilla destino no está vacía.")

        dr = tr - fr
        dc = tc - fc

        valid_dirs = self._move_dirs(piece)

        # Movimiento simple (1 diagonal)
        if (dr, dc) in valid_dirs:
            self.board[tr][tc] = piece
            self.board[fr][fc] = self.EMPTY
            self._promote_if_needed((tr, tc))
            self._toggle_turn()
            winner = self._winner_if_any()
            return MoveResult(True, "Movimiento realizado.", captured=False, winner=winner)

        # Captura simple (2 diagonales)
        if (dr // 2, dc // 2) in valid_dirs and abs(dr) == 2 and abs(dc) == 2:
            mr, mc = fr + dr // 2, fc + dc // 2
            middle_piece = self.board[mr][mc]
            if self._is_opponent_piece(middle_piece):
                self.board[tr][tc] = piece
                self.board[fr][fc] = self.EMPTY
                self.board[mr][mc] = self.EMPTY
                self._promote_if_needed((tr, tc))
                self._toggle_turn()
                winner = self._winner_if_any()
                return MoveResult(True, "Captura realizada.", captured=True, winner=winner)

        return MoveResult(False, "Movimiento inválido según reglas de damas.")

    def _toggle_turn(self) -> None:
        self.current_player = 2 if self.current_player == 1 else 1

    def _promote_if_needed(self, pos: Position) -> None:
        r, c = pos
        piece = self.board[r][c]
        if piece == "b" and r == 0:
            self.board[r][c] = "B"
        elif piece == "r" and r == 7:
            self.board[r][c] = "R"

    def _winner_if_any(self) -> Optional[int]:
        flat = [p for row in self.board for p in row]
        has_black = any(p in {"b", "B"} for p in flat)
        has_red = any(p in {"r", "R"} for p in flat)

        if has_black and has_red:
            return None
        if has_black:
            return 1
        if has_red:
            return 2
        return None

    def render(self) -> str:
        map_piece = {
            self.EMPTY: "⬜",
            "b": "⚫",
            "B": "♚",
            "r": "🔴",
            "R": "👑",
        }

        header = "   A B C D E F G H"
        rows = [header]
        for r in range(8):
            label = str(8 - r)
            line = [label]
            for c in range(8):
                piece = self.board[r][c]
                if piece == self.EMPTY and (r + c) % 2 == 1:
                    line.append("⬛")
                else:
                    line.append(map_piece[piece])
            rows.append(f"{label}  " + " ".join(line[1:]))

        turn_name = "Negras" if self.current_player == 1 else "Rojas"
        rows.append(f"Turno: {turn_name}")
        return "\n".join(rows)
