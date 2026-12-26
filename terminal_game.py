# _______WORKING______

import random

player1_marked = [
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False]
]

player2_marked = [
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False],
    [False,False,False,False,False]
]

player1_wpatterns = [
    # ROW PATTERNS (5)
        [(0,0),(0,1),(0,2),(0,3),(0,4)],
        [(1,0),(1,1),(1,2),(1,3),(1,4)],
        [(2,0),(2,1),(2,2),(2,3),(2,4)],
        [(3,0),(3,1),(3,2),(3,3),(3,4)],
        [(4,0),(4,1),(4,2),(4,3),(4,4)],
    # COLUMN PATTERNS (5) 
        [(0,0),(1,0),(2,0),(3,0),(4,0)],
        [(0,1),(1,1),(2,1),(3,1),(4,1)],
        [(0,2),(1,2),(2,2),(3,2),(4,2)],
        [(0,3),(1,3),(2,3),(3,3),(4,3)],
        [(0,4),(1,4),(2,4),(3,4),(4,4)],
    # DIAGONAL PATTERNS (2) 
        [(0,0),(1,1),(2,2),(3,3),(4,4)],
        [(0,4),(1,3),(2,2),(3,1),(4,0)]
]

player2_wpatterns = [
    # ROW PATTERNS (5)  
        [(0,0),(0,1),(0,2),(0,3),(0,4)],
        [(1,0),(1,1),(1,2),(1,3),(1,4)],
        [(2,0),(2,1),(2,2),(2,3),(2,4)],
        [(3,0),(3,1),(3,2),(3,3),(3,4)],
        [(4,0),(4,1),(4,2),(4,3),(4,4)],
    # COLUMN PATTERNS (5) 
        [(0,0),(1,0),(2,0),(3,0),(4,0)],
        [(0,1),(1,1),(2,1),(3,1),(4,1)],
        [(0,2),(1,2),(2,2),(3,2),(4,2)],
        [(0,3),(1,3),(2,3),(3,3),(4,3)],
        [(0,4),(1,4),(2,4),(3,4),(4,4)],
    # DIAGONAL PATTERNS (2) 
        [(0,0),(1,1),(2,2),(3,3),(4,4)],
        [(0,4),(1,3),(2,2),(3,1),(4,0)]
]

player1_arena = []
player2_arena = []
overall_marked = []

number_count=0
count1=0
count2=0

# FUNCTIONS OF THE GAME

# 1.ARENA_GENERATOR => ARENA generating function
# GENERATES NEW BOXES/ARENA WITH NEW SUFFLED NUMBERS FOR EACH PLAYER FOR EACH NEW GAME PLAYED
def arena_generator(player):

    pool = list(range(1, 26))
    random.shuffle(pool)

    print(f"Arena generated for player {player}:\n")
    for i in range(5):
       print(pool[i*5:(i+1)*5])
       if(player ==1):
           player1_arena.append(pool[i*5:(i+1)*5])
       if(player ==2):
           player2_arena.append(pool[i*5:(i+1)*5])


# 2.BINGO => THE NUMBER MARKER
# ACCEPTS NUMBER, MARKS IT IN BOTH ARENAS AND RETURNS THE MARKING STATUS 
def bingo (a):
    global number_count
    global Game_on

    list1 = False
    list2 = False
    if Game_on == False:
        print('Game is off')
        return False

    else:
        if(a in overall_marked):
                    print('Number already marked')
                    return False
        
        if a in range (1 , 26) and (a not in overall_marked):
            # Player 1 Arena
            for row,number_list in enumerate(player1_arena):
                for col,number in enumerate(number_list):
                    if number == a :
                        if player1_marked[row][col] == False:
                            print('Position of number in arena1 is:',(row,col))
                            player1_marked[row][col]=True
                            list1 = True

            # Player 2 Arena
            for row,number_list in enumerate(player2_arena):
                for col,number in enumerate(number_list):
                    if number == a :
                        if player2_marked[row][col] == False:
                            print('Position of number in arena2 is:',(row,col))
                            player2_marked[row][col]=True
                            list2 = True

        # invalid number slection
        elif(a not in range(1,26)):
            print('Invalid number. Select a valid number from 1 to 25')  
            return False   
        
   # Return marking status   
    if list1 == True and list2 == True:
        overall_marked.append(a)
        number_count+=1
        return True


# ACCEPTS NUMBER, MARKS IT IN BOTH ARENAS AND RETURNS THE MARKING STATUS 
# THE UPGRADED VERSION
# 2.BINGO1
def bingo1 (a):
    global number_count
    global Game_on

    list1 = False
    list2 = False

    pos1 = None
    pos2 = None

    if(Game_on == False):
        print('game is off')
        return False

    else:
        if(a in overall_marked):
           print('Number already marked')
           return False

        if(a not in range(1,26)):
            print('Invalid number. Select a valid number from 1 to 25')  
            return False 

        # Player 1 Arena
        for row,number_list in enumerate(player1_arena):
            for col,number in enumerate(number_list):
                if number == a:
                    pos1 = (row,col)
                    list1 = True
                    break
            if list1:
                break

        # Player 2 Arena
        for row,number_list in enumerate(player2_arena):
            for col,number in enumerate(number_list):
                if number == a:
                    pos2 = (row,col)
                    list2 = True
                    break
            if list2:
                break

        if list1 and list2:

           row, col = pos1
           row2, col2 = pos2

        # Check consistency before updating
           if player1_marked[row][col] == False and player2_marked[row2][col2] == False:

            player1_marked[row][col] = True
            player2_marked[row2][col2] = True

            overall_marked.append(a)
            number_count += 1

            print('Position in arena 1:', pos1)
            print('Position in arena 2:', pos2)

            return True

           else:
            print('Internal server error : Matrix working innefficient')
            return False

        else:
            print('Number not found for either matrixes')
            return False


# THE WINNING CHECK FUNCTIONS
# 1.CHECKWIN_1 => THE FUNCTION TO CHECK WHEATHER THE WINNING PATTERNS OF PLAYER WITH ARENA_1 ARE COMPLETED
# CURRENTLY ON STANDBY
def checkWin_player(player_patterns,player_marked,player):
    global count1, count2
    n=0
    print(f'CheckWin{player} starts\n')

    for pattern in player_patterns[:]:
        n+=1
        # print('n:',n)
        completed = True
        # print('assessing pattern:',pattern)

        for row,col in pattern:
            # print(row,col)
            
            if player_marked[row][col] == False:
                completed = False
                # print((row,col),': not yet marked by user pattern not completed')
                break 
        # print('completed status:',completed)    
        if completed == True:
            # print('pattern completed and removed:',pattern)
            player_patterns.remove(pattern)
            if(player==1):count1+=1
            if(player==2):count2+=1
            
        print(f'CheckWin{player} Ends...\n') 
        if (player == 1 and count1 >= 5):
            return (True)
        if (player == 2 and count2 >= 5):
            return (True)
    return False



# GAME => HEART OF THE SYSTEM
# SETS THE GAME LOGIC AND DECIDE THE WINNER AND DRAW LOGIC
# IN USE
def Game():
    global Game_on

    player1,player2 = 'player','watcher'
    Game_on=True
    # Generate the arenas
    arena_generator(1)
    arena_generator(2)

    while True:
        print('Game is on!')

        if(Game_on == False):
            print('Game terminated')
            exit(0)

        if(Game_on == True):

            # if all elements are marked then draw it out
            if(len(overall_marked)== 25):
                print('All elements marked. Exiting game as Draw')
                return

            # take input from users
            user='user1' if player1 == 'player' else 'user2'

            try:
              a = int(input(f"Enter choice player {user}: "))
            except ValueError:
              print('Invalid input. Enter an integer.')
              continue

            print('Selected number is:',a)

            # mark the number on both sides and take the marking status
            marker = bingo1(a)

            # check for win conditions on both the players and record the statuses
            if(marker == True):
                player1_win_status = checkWin_player(player1_wpatterns,player1_marked,1)
                player2_win_status = checkWin_player(player2_wpatterns,player2_marked,2)
                
                if(player1_win_status== True and player2_win_status== True):
                    print('Both players have Achived a BINGO')
                    print('Game ends in draw ')
                    Game_on = False

                elif(player2_win_status == True):
                    print('User2 won the game. BINGO!!')
                    Game_on = False

                elif(player1_win_status== True):
                    print('User1 won the game. BINGO!!')
                    Game_on = False

                else:
                    player1,player2 = player2,player1
                    Game_on = True



Game()