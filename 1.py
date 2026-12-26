import random


elements = random.sample(range(1,101),5)
elementS = random.sample(range(1,101),5)
for element in elements:
    list.append(element)
for element in elementS:
    list.append(element)
print(elements)

for i in range (1,6):
    elements = random.sample(range(1,26),5)
    for element in elements:
        if(element not in list):
            list.append(element)

print(list)


# print(pool[5:9])   