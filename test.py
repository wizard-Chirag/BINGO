import time

player1_arena = [
    [7,8,11,12,15],
    [18,10,20,14,23],
    [1,2,3,4,5],
    [9,6,22,13,16],
    [17,19,21,24,25]
]

player2_arena = [
    [1,19,10,25,9],
    [18,2,12,8,24],
    [14,17,3,16,15],
    [20,7,13,4,23],
    [6,21,11,22,5]
]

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
    # DIAGONAL PATTERNS (5) 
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
    # DIAGONAL PATTERNS (5) 
        [(0,0),(1,1),(2,2),(3,3),(4,4)],
        [(0,4),(1,3),(2,2),(3,1),(4,0)]
]

overall_marked = []
number_count=0
count=0
Game_on = False

def bingo (a):
    global number_count
    global Game_on
    print('welcome to BINGO!\n')

    list1 = False
    list2 = False
    if Game_on == False:
        print('Game is off')
        return

    else:
        if a in range (1 , 26) and (a not in overall_marked):
            for row,number_list in enumerate(player1_arena):
                
                for col,number in enumerate(number_list):
                    if number == a :
                        if player1_marked[row][col] == False:
                            print('Position of number in arena1 is:',(row,col))
                            player1_marked[row][col]=True
                            list1 = True
                
            for row,number_list in enumerate(player2_arena):
                
                for col,number in enumerate(number_list):
                    if number == a :
                        if player2_marked[row][col] == False:
                            print('Position of number in arena2 is:',(row,col))
                            player2_marked[row][col]=True
                            list2 = True
        
        else:
            print('Invalid choice select between 1-25')   
            return            
                
        if list1 == True and list2 == True:
            overall_marked.append(a)
            number_count+=1

            
def checkWin_player1():
    global count
    n=0
    print('CheckWin1 starts\n')

    for pattern in player1_wpatterns[:]:
        n+=1
        print('n:',n)
        completed = True
        print('assessing pattern:',pattern)

        for row,col in pattern:
            print(row,col)
            
            if player1_marked[row][col] == False:
                completed = False
                print((row,col),': not yet marked by user pattern not completed')
                break 
        print('completed status:',completed)    
        if completed == True:
            print('pattern completed and removed:',pattern)
            player1_wpatterns.remove(pattern)
            count+=1
            
    print('CheckWin2 Ends...') 

def checkWin_player2():
    global count
    n=0
    print('CheckWin2 starts\n')

    for pattern in player2_wpatterns[:]:
        n+=1
        print('n:',n)
        completed = True
        print('assessing pattern:',pattern)

        for row,col in pattern:
            print(row,col)
            
            if player2_marked[row][col] == False:
                completed = False
                print((row,col),': not yet marked by user pattern not completed')
                break 
        print('completed status:',completed)    
        if completed == True:
            print('pattern completed and removed:',pattern)
            player2_wpatterns.remove(pattern)
            count+=1
            
    print('CheckWin2 Ends...') 

def run_task():
    try:
        while True:
            print("Working...")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        print("Cleaning up resources...")

player_status = ['player','watcher']
player1,player2 = player_status[0],player_status[1]
def Game():
    global Game_on
    Game_on=True
    while True:
        print('Game is on!')
        if(Game_on == False):
            print('Game terminated')
            exit(0)

        if(Game_on == True):
            player1,player2 = player_status[0],player_status[1]
            a = input("Enter choice player")
            bingo(a)
            checkWin_player1()
            checkWin_player2()
            
            # player1,player2 = player2,player1 



Game()    


# bingo(7)
# bingo(8)
# bingo(11)
# bingo(12)
# bingo(15)
# bingo(1)
# bingo(2)
# bingo(3)
# bingo(4)
# bingo(5)
# bingo(18)
# bingo(17)
# bingo(9)
# bingo(10)
# bingo(13)
# bingo(25)
# bingo(17)
# bingo(14)
# bingo(6)
# checkWin_player1()
# print('number count:',number_count)
# print('pattern count:',count)
# print(overall_marked)
# print(player2_marked)