preco = 5
nome = input("Quem é? ")
quantos = int(input("Quantos? "))
conta = quantos * preco
print(nome, "deve", conta)
dinheiro = int(input("Quanto tu tem? "))
if dinheiro >= conta:
    print("Pode levar")
else:
    print("Rua!")
