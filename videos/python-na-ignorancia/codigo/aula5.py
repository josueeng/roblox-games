preco = 5
nome = input("Quem é? ")
quantos = int(input("Quantos? "))
conta = quantos * preco
print(nome, "deve", conta)

while conta > 0:
    print("Paga,", nome)
    conta = conta - 5
print("Milagre. Pagou.")
