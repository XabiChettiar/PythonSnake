import random

def game(computer,user):
    if computer==user:
        return None
    if user=='s' and computer=="w":
        # print("user won")
        return True
    elif user=='s' and computer=="g":
        # print("comp won")
        return False
    elif user=='w' and computer=="s":
        # print("comp won")
        return False
    elif user=='w' and computer=="g":
        # print("user won")
        return True
    elif user=='g' and computer=='s':
        # print("user won")
        return True
    elif user=='g' and computer=='w':
        # print("comp won")
        return False

compNum=random.randint(1,3)

if compNum==1:
    computer='s'
elif compNum==2:
    computer='w'
elif compNum==3:
    computer='g'


print("snake=s, Water= w, Gun= g")

user=input("select an option: ").lower()

result=game(computer,user)

if result==True:
    print("Won")
elif result==None:
    print("draw")
elif result==False:
    print("lost")

print(f"user chose {user} and computer chose {computer}")
