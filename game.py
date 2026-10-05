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
