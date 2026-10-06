#Name: Jared Kelly
#Prof: Dr.Schwesinger
#Date: 10/5/2026
#Purpose: evaluate the game states

#Name: evaluate
#Param: state-game state to score, player-player whose perspective is scored
#Return: positive for win, negative for loss, otherwise zero
#Prupose: provide a basic eval for the search
def evaluate(state, player):
    winner = state.get_winner()

    #basic eval rn will update/expand later
    if winner == player:
        return 10000

    if winner is not None:
        return -10000

    return 0
