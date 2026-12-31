preco = 5
nome = input("Quem é? ")
quantos = int(input("Quantos? "))
conta = quantos * preco
print(nome, "deve", conta)

while conta > 0:
    print("Paga,", nome)
print("Milagre. Pagou.")
