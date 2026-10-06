#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: represent and parse game state

from dataclasses import dataclass


#Name: GameState
#Param: player-the player whose turn it is, black-sorted tuple of piece positions, red-sorted tuple of piece positions
#Purpose: current turn and both players pieces
@dataclass(frozen = True)
class GameState:
    player: str
    black: tuple[int, ...]
    red: tuple[int, ...]

    #Name: from_line
    #Param: cls-class used to construct game state, line-input string containing current player folowed by the piece positions
    #Return: GameState with sorted inventories
    #Purpose: help get the game state
    @classmethod
    def from_line(cls, line):
        parts = line.split()

        if len(parts) != 11:
            raise ValueError("expected player and ten piece positions")

        player = parts[0]
        if player not in("B", "R"):
            raise ValueError("player must be R or B")
        positions = [int(position) for position in parts[1:]]

        if any(position < 0 or position > 36 for position in positions):
            raise ValueError("Piece positions must be between 0 and 36")

        #ignore unplaced pieces when checking for duplicated positions
        placed_positions = [position for position in positions if position != 0]
        
        if len(placed_positions) != len(set(placed_positions)):
            raise ValueError("place pieces cannot occupy the same square")

        black = tuple(sorted(positions[:5]))
        red = tuple(sorted(positions[5:]))

        return cls(player, black, red)

    #Name: get_moves
    #Param: self-current game state object
    #Return: sorted list of legal moves (source, dest)
    #Purpose: genterate drop or slide moves for current player
    def get_moves(self):
        if self.player == "B":
            pieces = self.black
        else:
            pieces = self.red

        occupied = set(self.black + self.red)

        occupied.discard(0)
        
        if 0 in self.black or 0 in self.red:
            return self.get_drop_moves(pieces, occupied)

        return self.get_slide_moves(pieces, occupied)

    #Name: get_drop_moves
    #Param:self-curremt game state object, pieces-current players inventory, occupied-set of board positions
    #Return: list of drop moves sorted by dest
    #Purpose: find empty squares where a piece can be dropped
    def get_drop_moves(self, pieces, occupied):
        if 0 not in pieces:
            return []

        moves = []
        for target in range(1,37):
            if target not in occupied:
                moves.append((0, target))

        return moves

    #Name:get_slide_moves
    #Param: self-current game state obj, pieces-current players inventory, occupied-set of board positions 
    #Return: list of slide moves sorted by source and dest
    #Purpose: find empty squares for each placed piece
    def get_slide_moves(self, pieces, occupied):
        directions = (
                (-1, -1), (-1, 0), (-1, 1),
                (0, -1), (0, 1),
                (1, -1), (1, 0), (1, 1)
                )
        moves = []

        for source in pieces:
            row, col = divmod(source - 1, 6)

            for row_change, col_change in directions:
                new_row = row + row_change
                new_col = col + col_change

                if not (0 <= new_row < 6 and 0 <= new_col < 6):
                    continue

                target = new_row * 6 + new_col + 1
                if target in occupied:
                    continue

                moves.append((source, target))

        return sorted(moves)

    #Name: apply_move
    #Param: self- current game state, move-legal move (source, dest)
    #Return: new GameState after the move
    #Purpose: apply a move from get_moves
    def apply_move(self, move):
        source, target = move

        if self.player == "B":
            pieces = list(self.black)
        else:
            pieces = list(self.red)

        #replace a zero or pices current position
        pieces[pieces.index(source)] = target
        updated_pieces = tuple(sorted(pieces))

        if self.player == "B":
            return GameState("R", updated_pieces, self.red)
        
        return GameState("B", self.black, updated_pieces)

    #Name: get_win_patterns
    #Param: none
    #Return: list of tuples containing the win positions
    #Purpose: generate lines, squares, and diamonds within board
    @staticmethod
    def get_win_patterns():
        shapes = (
                #horizontal, vertical, and diagonal
                ((0, 0), (0, 1), (0, 2), (0, 3)),
                ((0, 0), (1, 0), (2, 0), (3, 0)),
                ((0, 0), (1, 1), (2, 2), (3, 3)),
                ((0, 0), (1, -1), (2, -2), (3, -3)),

                #square
                ((0, 0), (0, 1), (1, 0), (1, 1)),

                #horizontal diamonds
                ((0, 0), (0, 1), (1, 1), (1, 2)),
                ((0, 1), (0, 2), (1, 0), (1, 1)),

                #vertical diamonds
                ((0, 0), (1, 0), (1, 1), (2, 1)),
                ((0, 1), (1, 0), (1, 1), (2, 0))
                )

        patterns = []

        for position in range(1, 37):
            row, col = divmod(position - 1, 6)

            for shape in shapes:
                squares = [
                        (row + row_change, col + col_change)
                        for row_change, col_change in shape
                        ]

                if any(r < 0 or r >= 6 or c < 0 or c >= 6 for r, c in squares):
                    continue

                pattern = tuple(r * 6 + c + 1 for r, c in squares)
                patterns.append(pattern)
            
        return patterns

    #Name: get_winner
    #Param: self-current game object
    #Return: the winner B or R
    #Purpose: check whether either player wins
    def get_winner(self):
        black = set(self.black)
        red = set(self.red)

        for pattern in self.get_win_patterns():
            if black.issuperset(pattern):
                return "B"

            if red.issuperset(pattern):
                return "R"

        return None
        
