import mysql.connector
from datetime import datetime, timedelta


conexao = mysql.connector.connect(
    host="localhost",
    user="root",
    password="*****"
)

cursor = conexao.cursor()


cursor.execute("CREATE DATABASE IF NOT EXISTS fiadodb")
cursor.execute("USE fiadodb")

cursor.execute("""
CREATE TABLE IF NOT EXISTS devedores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100),
    valor DECIMAL(10,2),
    data_fiado DATE,
    observacao TEXT,
    pago BOOLEAN DEFAULT 0
)
""")

print("Banco e tabela criados com sucesso!")

# ======================================
# FUNÇÕES
# ======================================

def cadastrar():
    nome = input("Nome do devedor: ")
    valor = float(input("valor devido: "))
    observacao = input("observação (opcional): ")

    comando = "INSERT INTO devedores (nome, valor, data_fiado, observacao) VALUES (%s, %s, %s, %s)"
    dados = (nome, valor, datetime.now().date(), observacao)

    cursor.execute(comando, dados)
    conexao.commit()
    print("cadastro realizado com sucesso!")


def listar():
    cursor.execute("SELECT * FROM devedores WHERE pago = 0")
    resultados = cursor.fetchall()

    if not resultados:
        print("nenhum devedor registrado.")
        return

    for linha in resultados:
        print(f"ID: {linha[0]} - Nome: {linha[1]} - Valor: R$ {linha[2]} - Data: {linha[3]}")


def quitar():
    id_dev = int(input("ID do devedor para quitar: "))
    comando = "UPDATE devedores SET pago = 1 WHERE id = %s"
    cursor.execute(comando, (id_dev,))
    conexao.commit()
    print("Dívida quitada com sucesso!")


def aplicar_juros():
    cursor.execute("SELECT id, valor, data_fiado FROM devedores WHERE pago = 0")
    resultados = cursor.fetchall()

    for id_dev, valor, data_fiado in resultados:
        dias_passados = (datetime.now().date() - data_fiado).days

        if dias_passados > 30:
            novo_valor = valor * 1.10  # juros de 10%
            comando = "UPDATE devedores SET valor = %s WHERE id = %s"
            cursor.execute(comando, (novo_valor, id_dev))
            conexao.commit()
            print(f"Juros aplicados ao ID {id_dev}! novo valor: R${novo_valor:.2f}")

def deletar():
    id_dev = int(input("ID do devedor para excluir definitivamente: "))

    # Verifica se o ID existe
    cursor.execute("SELECT * FROM devedores WHERE id = %s", (id_dev,))
    resultado = cursor.fetchone()

    if not resultado:
        print("ID não encontrado! Nenhum registro deletado.")
        return
    
    confirmar = input(f"Tem certeza que deseja excluir o registro ID {id_dev}? (s/n): ").lower()

    if confirmar == "s":
        cursor.execute("DELETE FROM devedores WHERE id = %s", (id_dev,))
        conexao.commit()
        print("Registro deletado com sucesso!")
    else:
        print("Operação cancelada.")



def menu():
    while True:
        print("\n== SISTEMA DE FIADO ==")
        print("1. Cadastrar novo fiado")
        print("2. Listar devedores")
        print("3. Quitar dívida")
        print("4. Aplicar juros (30+ dias)")
        print("5. Deletar registro")
        print("6. Sair")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar()
        elif opcao == "2":
            listar()
        elif opcao == "3":
            quitar()
        elif opcao == "4":
            aplicar_juros()
        elif opcao == "5":
            deletar()
        elif opcao == "6":
            break
        else:
            print("Opção inválida.")


menu()

cursor.close()
conexao.close()
