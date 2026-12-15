import numpy as np

hours = np.arange(0, 22, 3)
line = np.linspace(0, 1, 5)
zeros = np.zeros(6, dtype=int)
unknown_table = np.full((2, 3), -1)
identity = np.eye(3)

print("Задание 1:")
print(hours)
print(hours.shape, hours.ndim, hours.size, hours.dtype)
print()

print("Задание 2:")
print(hours[2])
print(hours[-1])
print(hours[2:6])
print(hours[::2])
print(hours[::-1])
print()

row1 = [12, 14, 13, 15]
row2 = [11, 13, 16, 17]
row3 = [10, 12, 15, 18]
temperatures = np.array([row1, row2, row3])

print("Задание 3:")
print(temperatures.shape, temperatures.ndim, temperatures.size)
print(temperatures[1, 2])
print(temperatures[0])
print(temperatures[:, -1])
print(temperatures[:2, 1:])
print(temperatures[:2, 1:3])
print()

matrix = np.arange(1, 26).reshape(5, 5)

print("Задание 4:")
part1 = matrix[:3]
print(part1)
print(part1.shape)

part2 = matrix[-2:]
print(part2)
print(part2.shape)

part3 = matrix[:, :2]
print(part3)
print(part3.shape)

part4 = matrix[1:4, 2:5]
print(part4)
print(part4.shape)

part5 = matrix[3:, 3:]
print(part5)
print(part5.shape)
print()


vector = np.array([10, 20, 30, 40, 50])
vector[1:4] = 0

small_matrix = np.arange(1, 10).reshape(3, 3)
small_matrix[0, :] = -1
small_matrix[1:, 1:] = 9

changed_hours = hours.copy()
changed_hours[2:5] = 99
changed_hours[::2] = -1

print("Задание 5:")
print(changed_hours)
print(hours)

changed_matrix = matrix.copy()
changed_matrix[1, :] = 0
changed_matrix[:, -1] = -1
changed_matrix[1:4, 1:4] = 100

print(changed_matrix)
print(matrix)
print()


numbers = np.arange(12)
table = numbers.reshape(3, 4)
transposed = table.T

print("Задание 6:")
print(numbers.shape)
print(table.shape)
print(transposed.shape)
