num = int(input("Enter a number: "))
for x in range(num):
    for x in range(num,0,-1):
        print(f"{x}", end=" ")
    num -= 1
    print()

