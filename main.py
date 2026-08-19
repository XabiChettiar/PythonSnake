import random

compNum=random.randint(1,3)

if compNum==1:
    computer='s'
elif compNum==2:
    computer='w'
elif compNum==3:
    computer='g'


print("snake=s, Water= w, Gun= g")

user=input("select an option: ").lower

if user=='s' and computer=="s":
    print("draw")
elif user=='s' and computer=="w":
    print("user won")
elif user=='s' and computer=="g":
    print("comp won")
elif user=='w' and computer=="s":
    print("comp won")
elif user=='w' and computer=="w":
    print("draw")
elif user=='w' and computer=="g":
    print("user won")
elif user=='g' and computer=='s':
    print("user won")
elif user=='g' and computer=='w':
    print("comp won")
elif user=='g' and computer=='g':
    print("draw") 

